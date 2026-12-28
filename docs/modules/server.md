# Exam runner backend (server/)

> **2026-12-12** (docs/VISION.md, fifteenth to seventeenth statements): the SOI-R take carries its norm
> position as `soir.norm.*` keys (not `extra.norm`); the engines' readings are stored as keys by the
> ingest. Borderline is re-scored only when a module that descends to Tiferet changed in the session
> (PAS, QCAE, RAADS-R, Jyotish: read from tree.json and the registry by `passage.reaching("borderline")` since 2026-12-20, X24 of docs/OPEN-ITEMS.md; no list in code), never because of SOI-R or Anima / Animus;
> at a finish the Borderline scorer is handed the profile opened at the finish date for those spheres and Tiferet itself (M2);
> the exam runner reads the primitive pole an exam item is worded from through the opened profile (`App._exam_profile_values`);
> its self-harm flag is a value of the take (no copy from `extra.flags`). Where this page says
> `extra.norm`, read the keys.

An HTTP API that the UI prototype (`ui/prototype`) can drive: sign-in, birth data, exams with
ask-once and split responses, scoring into the Universal Profile, and the outputs (insights,
write-up, JSON export). It also serves the prototype's live mode and the soul renderer from the
same origin, so one process is the whole app (§11). Status: proposed.

```sh
./server/run.sh                                     # the whole app: http://127.0.0.1:8750/ (§11)
./server/run.sh --offline                           # the same on the ~100-place GeoNames fixture, no download
cd server
pip install -r requirements.txt
MC_DEV_LOGIN=1 python3 -m examrunner serve          # http://127.0.0.1:8750; first start builds geonames.sqlite (§4.1)
# offline, on the test fixture's places:
python3 -m examrunner.geonames_import build --src tests/fixtures/geonames --db geonames-fixture.sqlite
MC_DEV_LOGIN=1 MC_GEONAMES_DB=geonames-fixture.sqlite python3 -m examrunner serve
python3 -m unittest discover -s tests -t . -v       # the server suite in one process
python3 ../tools/run_checks.py                      # what CI runs: every suite, side by side (see below)
python3 -m examrunner backup                        # online copy of both stores (§12)
python3 -m examrunner query --current               # read the stores with SQL (§12)
```

Alpha QA from GitHub, in a Codespace: `docs/ALPHA-QA.md`.

**The checks.** `tools/run_checks.py` runs every test suite of the repository side by side, one worker
per processor: the server suite one process per test (per class where a class sets something up once),
each module suite one process per class. `python3 tools/run_checks.py server` runs one suite;
`--pg URL` adds the server suite and the profile store's suite on a PostgreSQL server
(`tools/local_pg.sh start DIR` gives one). Three things to know:

- A folder of test files that the runner's list does not cover stops the run with its name. Add
  the folder to the list at the top of the file.
- Tests in separate processes cannot see what an earlier test left behind. A fault that shows only
  that way needs the one-process command above, or `--serial`. Run one of them before a release.
- Do not start two runs at once on one checkout: the intake tests make a tmp folder inside it.

## 1. Stack, and why

Standard library `http.server` (`ThreadingHTTPServer`) and `sqlite3` (with FTS5), plus five pinned
packages (`requirements.txt`): **PyJWT** and **cryptography** for ID token signatures and the Apple
client secret, **jsonschema** (the profile store validates its exports), **timezonefinder** for an
offline IANA zone lookup from coordinates, **tzdata** (the IANA tz database for `zoneinfo`).

- Every module the server calls (exams, consistency, scorers, `uprofile`, descent, insights,
  write-up) is plain synchronous Python on the standard library. A framework would add a
  dependency tree and an async model none of them use.
- The API is about twenty JSON routes with bearer tokens; a regex route table and one handler
  cover it (`examrunner/app.py`), and `App.dispatch()` can be called without a socket, which the
  tests use.
- ID token verification is the one place where hand-written crypto would be a risk, so it uses
  PyJWT, the common library for it.
- If the API grows (streaming, many concurrent users), Starlette with uvicorn is the step up;
  the handlers are already `(request) -> (status, body)`.

## 2. Configuration (environment variables)

| Variable | Default | Meaning |
|---|---|---|
| `MC_HOST`, `MC_PORT` | `127.0.0.1`, `8750` | listen address. Without `MC_PORT` the port is `PORT` when set (container hosts such as Cloud Run set it), else 8750; `server/run.sh` and the codespace set `MC_PORT=8750`, so a stray `PORT` does not move them |
| `MC_PUBLIC_URL` | `http://host:port` | the public origin: base of the default redirect URIs and of the page a redirect sign-in returns to. Behind Vercel, the Vercel address (§11, `docs/DEPLOY.md`) |
| `MC_DATA_DIR` | unset | one directory for every store; the three file defaults below are put in it (a persistent volume in deployment) |
| `MC_DB` | `examrunner.sqlite` | the runner's store: accounts, sign-in sessions, birth data, exam sessions, answers. A path (SQLite) or a `postgresql://` URL (§12) |
| `MC_PROFILE_DB` | `profile.sqlite` | the Universal Profile store (`modules/profile`); a path or a `postgresql://` URL |
| `MC_DB_BUSY_TIMEOUT_MS` | `10000` | how long a SQLite writer waits for another before failing |
| `MC_UI_URL` | the live UI when `MC_SERVE_UI` is on | after a redirect sign-in, send the browser to `MC_UI_URL#token=…`; unset and no UI served: the callback answers JSON |
| `MC_SERVE_UI` | on | serve `ui/prototype` and the renderer from this origin (§11) |
| `MC_OWNER_PASS_HASH` | unset | enables owner access (§3.1): the value `python -m examrunner owner-hash` prints |
| `MC_OWNER_RATE`, `MC_OWNER_RATE_WINDOW` | `5`, `900` | owner access attempts allowed per client address per window (seconds); four times that overall |
| `MC_TRUST_PROXY` | off | `1`: take the client address from `X-Forwarded-For`, its first entry (behind a reverse proxy; whether Vercel puts the visitor's address there for an outside origin was not confirmed, and a caller of the container's own address can set the entry itself). Used only by the owner access rate limit |
| `MC_LOG_LEVEL`, `MC_LOG_FILE`, `MC_LOG_DEBUG` | `INFO` for `serve`, `stderr`, off | structured logs (docs/modules/logging.md) |
| `MC_CORS_ORIGINS` | none | comma-separated origins allowed to call the API from a browser (`*` for any) |
| `MC_SESSION_DAYS` | 30 | sign-in session lifetime |
| `MC_DEV_LOGIN` | off | `1` enables `POST /api/auth/dev` (no provider; for local work and CI) |
| `MC_GUEST_LOGIN` | off | `1` enables `POST /api/auth/guest` ("Continue as guest", §3.2); `server/run.sh` and the codespace turn it on |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI` | | Google sign-in; enabled when the client id is set |
| `APPLE_CLIENT_ID`, `APPLE_TEAM_ID`, `APPLE_KEY_ID`, `APPLE_PRIVATE_KEY` or `APPLE_PRIVATE_KEY_FILE`, `APPLE_REDIRECT_URI` | | Sign in with Apple (Services ID, team, key id, the `.p8` key); enabled when the client id is set |
| `GOOGLE_JWKS_URI`, `APPLE_JWKS_URI` | the providers' published key sets | override for a test provider |
| `MC_GEOCODER` | `geonames` | `geonames` (local, §4.1), or the optional vendor fallbacks `nominatim`, `google`; `static` for tests |
| `MC_GEONAMES_DB` | `geonames.sqlite` | the local GeoNames place database |
| `MC_GEONAMES_BUILD` | on | build `MC_GEONAMES_DB` from download.geonames.org at start when it is missing |
| `MC_GEONAMES_URL` | `https://download.geonames.org/export/dump/` | where the dump files are fetched |
| `NOMINATIM_URL`, `NOMINATIM_USER_AGENT` | `https://nominatim.openstreetmap.org`, none | the Nominatim instance and the identifying User-Agent its usage policy asks for (required) |
| `GOOGLE_MAPS_API_KEY` | | Google Geocoding and Time Zone APIs |
| `MC_TIMEZONE` | `timezonefinder` | zone lookup for coordinates entered directly or by map pin: `timezonefinder` (offline), `google` or `static`. A GeoNames place brings its own zone |
| `MC_STATIC_PLACES` | | JSON list of places for `static` (`tests/fixtures/places.json`) |
| `MC_JYOTISH_DRV`, `MC_JYOTISH_EPHE` | unset | the Jyotish driver (`modules/jyotish/build/drv`) and ephemeris directory; unset: no chart. CI uses `modules/jyotish/stub/drv_stub.py` |
| `MC_BABYLONIAN_DRV` | `modules/babylonian/build/drv_bab` when it exists, else unset | the Babylonian driver (`modules/babylonian/build.sh`); unset: no Babylonian reading. Tests use `modules/babylonian/stub/drv_stub.py` |
| `MC_BABYLONIAN_EPHE` | `MC_JYOTISH_EPHE`, else the engine's default `modules/astrofait` | the Swiss Ephemeris directory for the Babylonian driver |
| `MC_ASTROLOG` | unset (`run.sh`, the devcontainer and the image set it) | the headless Astrolog for each subject's chart sphere, `scene.armillary` (`modules/visualizer/astrofait/build.sh` builds `build/astrolog`); unset: `scene.armillary` is null |
| `MC_ASTROLOG_EPHE` | `modules/astrofait` | the directory Astrolog runs in: the `.se1` ephemeris files and `astrolog.as` |
| `MC_SPHERE_CACHE` | `spheres` (in `MC_DATA_DIR`) | computed chart spheres, one JSON file per birth, named by the SHA-256 of the birth moment, place and chart arguments |
| `MC_CONSISTENCY_DECISIONS` | none | overlap decisions JSON, as `python3 -m consistency check --decisions` takes |
| `MC_BORDERLINE_AUTO` | on | re-run the Borderline composite after a session when the profile already has one |

## 3. Accounts

Google OAuth and Sign in with Apple, both OpenID Connect (owner decision).

- `POST /api/auth/{google|apple}/start` → `{authorization_url, state, nonce}`. The server stores
  state, nonce and (Google) a PKCE verifier; state lives ten minutes and is single use.
- Redirect flow: the provider returns to `/api/auth/{p}/callback` (GET for Google, form POST for
  Apple); the server exchanges the code at the token endpoint (Apple's client secret is an ES256
  JWT signed with the team key) and checks the ID token.
- Client-side flow (Google Identity Services, Sign in with Apple JS): the client passes the nonce
  from `start` to the provider and sends `{state, id_token}` to `/api/auth/{p}/id-token`.
- **ID token checks** (`examrunner/oidc.py`): signature against the provider's JWKS, key chosen
  by `kid` (re-fetched once a minute at most when a `kid` is unknown, for key rotation);
  algorithm RS256 only (so `none` and HS256 are refused); `iss` the provider's issuer; `aud` our
  client id; `exp`, `iat`, `sub` required, 60 s leeway; `nonce` equal to the one issued for that
  login. An unverified email is dropped.
- An account is keyed by `(provider, sub)` and owns one profile subject (`u-<hex>`).
- `POST /api/auth/dev {subject}` exists only with `MC_DEV_LOGIN=1`; otherwise 404, and it is not
  listed in `/api/auth/providers`.
- Sessions: a random bearer token, stored as its SHA-256. A session lasts `MC_SESSION_DAYS`. When a
  request finds less than half of that left, the server moves its end on by `MC_SESSION_DAYS`. With the
  default 30 days this happens at most once a day. An expired session is not renewed. Clients do nothing.

### 3.1 Owner access (early testing)

A passphrase sign-in for the owner before Google and Apple credentials exist. Separate from
`MC_DEV_LOGIN`.

- Enabled only when `MC_OWNER_PASS_HASH` is set; otherwise `POST /api/auth/owner` is 404 and it is
  not listed in `/api/auth/providers`. A malformed value stops the server at start.
- `python -m examrunner owner-hash` reads the passphrase (twice, hidden; or one line on stdin) and
  prints `pbkdf2_sha256$600000$<salt>$<hash>` (PBKDF2-HMAC-SHA256, 16-byte random salt). The
  passphrase is not stored anywhere.
- `POST /api/auth/owner {passphrase}` → `{token, account}` as the other sign-ins; the account is
  keyed by `(owner, owner)`. The derived key is compared with `hmac.compare_digest`.
- Rate limit (in memory, `examrunner/owner.py`): `MC_OWNER_RATE` attempts per client address per
  `MC_OWNER_RATE_WINDOW` seconds, and four times that across all clients; every attempt counts.
  Over the limit: `429 {error, retry_after}` with a `Retry-After` header, before the hash is computed.
- Each attempt is logged as `server.auth.owner` with `outcome` (`ok`, `refused`, `rate_limited`),
  never the passphrase.
- **No hash configured.** When `python -m examrunner serve` starts with neither
  `MC_OWNER_PASS_HASH` nor the development login, it uses the hash in
  `<data dir>/owner_pass_hash`; when that file does not exist it generates a passphrase (five
  groups of four letters and digits), writes only its hash there (mode 600), and prints the
  passphrase once to the terminal (stderr, not the log). Deleting the file and restarting gives a
  new one. `server.start` logs `owner_hash_source` (`environment`, `data dir`, `generated`).
- **Default hash.** `server/owner_pass_hash.default` holds the owner's default passphrase hash.
  `server/run.sh` and `.devcontainer/start.sh` export it as `MC_OWNER_PASS_HASH` when that is not
  already set (a Codespaces secret of that name wins). Codespaces setup: `docs/LIVE.md`.

### 3.2 Guest access

Sign-in with no name or password, beside owner access.

- Enabled only when `MC_GUEST_LOGIN=1`; otherwise `POST /api/auth/guest` is 404 and it is not
  listed in `/api/auth/providers` (listed as `{"id": "guest", "name": "Guest"}`).
- `POST /api/auth/guest` (no body) → `{token, account}`. Every call makes a new account keyed by
  `(guest, g-<32 hex>)`, with its own profile subject; the UI keeps the token in that browser's
  local storage, so the same browser returns to the same account until it signs out.
- Logged as `server.auth.guest`.

## 4. Birth data

- `GET /api/geocode?q=&limit=` (default 8, at most 20) → candidates `{name, lat, lon, tz,
  geonameid, country_code, city, region, country, population, source}`; `name` is "City, Region,
  Country".
- `PUT /api/me/birth {date, time | null, time_uncertainty_min?, place | null, tz?, fold?, utc_offset?, time_source?}`.
  `date` is required; `time` and `place` are optional (implementation_plan.md D6). `place` is
  `{geonameid}` (a chosen candidate), `{query}` (first hit) or `{name?, lat, lon}` (entered directly
  or by map pin; zone from `MC_TIMEZONE`); absent, `null` or `{}` means the place is unknown. `tz`
  (an IANA zone or a UTC offset such as `UTC+05:30`) is read only when there is no place; with a
  place the zone is the place's.
- `date` may not be later than today anywhere on Earth (UTC+14), and a date and time read as UTC may
  not be later than now: 400 otherwise, nothing stored (so no negative age reaches the SOI-R norms or
  the RAADS-R cover).
- The local time is read as UTC (§4.2) when a zone or `utc_offset` is known. The `subject.birth.*`
  take (Keter) is written first, with the fields that were given: it is the one store of the birth
  data (`pipeline.birth_subject`; a key an earlier version stored as a key observation and the entry
  lacks gets a null key observation in the same transaction). When the profile store refuses it the
  route is 503 and nothing else changes: the `birth` table, the readings and every reader keep the
  earlier data. Then the `birth` table row is written as a record of the request (place fields null
  when there is no place; it alone keeps `geocoder`, `country_code`, `updated_at` and the fields of
  "How the time is known" below). `GET
  /api/me/birth`, `GET /api/me` (`birth_data`), the export's `birth` and the scene's chart sphere read
  the profile's `subject.birth.*`, as SOI-R, RAADS-R, insights and the resolver do; nothing reads the
  table's copy of a profile field. Then the readings are computed; they complement each other
  (implementation_plan.md D7):
  - **always**: the Babylonian engine (`docs/modules/babylonian.md`) runs on what is there and its
    output is ingested (`--kind babylonian`, `observed_at` as for Jyotish): `--date`; `--tz` when a
    zone is known; `--lat --lon` with a place; `--time` with a place or a zone. Date only, or date and
    zone: level `date`, confidence 0.40 (with a time and a zone but no place, the `date` level read
    at that instant); date and place: `date_place`, 0.45; date, time and place: `full`, 0.55;
  - **time and place known**: the Jyotish engine runs as well and its output is ingested
    (`--kind jyotish`, with the birth-time uncertainty).
- Every submission adds a take of each reading it computes. A later full submission adds Jyotish
  beside the Babylonian reading; a later submission with less data adds a Babylonian take at that
  level (the latest take is the main observation, the earlier ones history). A reading that was not
  computed for this entry (not due, not set up, or failed) gets an empty take, Jyotish and the
  Babylonian reading alike, so a reading of the earlier birth data is not shown as this one's. The
  gather the outputs read holds both `jyotish.*` and `babylonian.*`.
- The Jyotish engine runs with `--asof` the day of entry, and its take carries that date
  (`observation.as_of`). The running periods (`jyotish.mahadasha`, `antardasha`, `pratyantardasha`,
  `sade_sati_phase`, `dhaiya`) are re-read for the gather's date whenever it differs from the take's
  own as-of (`modules/descent/asof.py`, called by `descent.gather.as_of_view`), also when the snapshot
  and the gather share a date, as they do in the server. A mahadasha the engine's sub-period lists do
  not cover has its antardashas and pratyantardashas laid out from it in Vimshottari proportion.
- Stored and returned: `place_name`, `lat`, `lon`, `tz`, `geonameid`, `utc`, `utc_offset`,
  `offset_source` (`tzdb`, `tzdb_fold`, `manual`), `time_check` (`ok`, `ambiguous`,
  `nonexistent`, `manual`). Returned only:
  - `chart`: the leading reading computed (`jyotish` when it was, else `babylonian`), or the status
    of the one that was due when none was computed: `not run: <reason>` (the driver is not
    configured) or `failed: <error>`;
  - `charts`: the readings computed, leading first: `["jyotish", "babylonian"]` with full data,
    `["babylonian"]` otherwise, `[]` when none was;
  - `chart_level`: `full` (time and place known), the Babylonian `input_level` (`date`,
    `date_place`), or null;
  - `jyotish`: `computed`, or `not run: <reason>` (for example `not run: birth time unknown;
    Babylonian reading computed`), or `failed: <error>`;
  - `babylonian`: `computed`, `not run: <reason>` or `failed: <error>`.
- Logged as `pipeline.birth` with `in: {time_known, place_known}` and `out: {chart, chart_level}`
  (the status word only, no error text).

### How the time is known

The shapes are in `docs/design/daily-loop-api.md` section 3. Code: `server/examrunner/birthrecord.py`.

- `time_source` is `memory`, `family`, `birth_certificate`, `hospital_record`, `other_record` or
  `unknown`. Left out of `PUT /api/me/birth`, it is stored as null. So sending the birth form again
  without it clears it.
- Every submission is a new `version`, 1 for the first. A record from before migration 0007 is
  version 1. `PUT` and `GET /api/me/birth` also give `version`, `time_source` and `time_attested_at`.
  `time_attested_at` is set when a time is entered with one of the three record sources.
- `POST /api/me/birth/time {time, time_source, time_uncertainty_min?, note?, fold?}` changes the time
  and keeps the date and the place. An offset the person gave by hand is kept. A record source with no
  uncertainty gets 5 minutes (decision P8); the others get none. 404 without birth data, 400 for a bad
  time or source, and the same 409 as the birth route for a repeated hour.
- It counts the sources that agree. The count is 2 when the previous time had a different, known source
  and the two times differ by no more than the larger uncertainty. Otherwise it is 1. It is stored as
  `time_sources` and passed to the Jyotish take (`birth_time_sources`).
- Its answer is `birth`, `version`, `jyotish`, `babylonian` and `changes`: what the recalculation
  changed, in words and dates. Running periods are read for the person's local date. A module with no
  reading before or after lists nothing. A fact only one side has shows the other as `not read`, or
  `not selected` for an omen.
- The Babylonian watch is not a profile value. It is kept with each version in the history. A record
  from before that has a full reading but no kept watch, so no watch change is listed for it.
- `GET /api/me/birth/history` lists the versions, newest first. The current one has `superseded_at`
  null. An empty list without birth data.
- Stored (migration 0007): `birth` gets `time_source`, `time_source_note`, `time_attested_at`,
  `time_sources` and `version`. The `birth_history` table holds, for each account and version, the
  record as JSON, its source, what the readings came to (`charts`), and when it was written and
  replaced.

### Demographics (asked once)

Two answers, asked once on the "About you" screen (the birth-data screen, before the first exam;
docs/VISION.md eleventh statement; `docs/audit/instrument-council/resolution.md` B): "Sex at birth"
(Male / Female / Intersex / Prefer not to say) and "What sex or gender do you identify with?" (Man /
Woman / Non-binary / Prefer not to say). Age is not asked: it is whole years from
`subject.birth.date`.

- `PUT /api/me/demographics {sex_at_birth, gender_identity}`: both required, values from
  `modules/anima_animus/routing.py` `ENUMS` (`male`, `female`, `intersex`, `unknown`; `man`,
  `woman`, `non-binary`, `unknown`; "Prefer not to say" is `unknown`); anything else is 400. Writes
  `subject.sex_at_birth` and `subject.gender_identity` as key observations of module `subject`
  (instrument "about you"), in one transaction, so the birth take keeps its values and a later birth
  take keeps these. These keys are the one store of the two answers. Returns the account as `GET
  /api/me`.
- `GET /api/me` adds `sex_at_birth`, `gender_identity` and `demographics` (true when both are
  answered), read from the profile's `subject.*` keys: what the runner treats as given and what the
  UI routes on are the same value.
- The account columns `sex_at_birth`, `gender_identity` and `demographics_at` (migration
  `0004_demographics.sql`, kept as it is) are no longer read or written. A store that holds answers
  there from before has them moved once, at start (`App._demographic_columns_to_profile`): an answer
  the profile lacks is written to it, then the columns are cleared, so no second copy is left.
- `anima_animus.input.*` are what the Anima / Animus scorer used when the take was scored (a forward
  derivation at scoring time); a later "About you" answer reaches the next take, not the stored one. A take
  written since 2026-12-20 (X21) stores none of them as values: `sex_now`, `orientation`, `presentation` and
  `partner_presentation` are its answer rows, and the reading function makes the four again.
  Readers of the subject's sex at birth or identity read `subject.*`.
- **Filled, not asked again.** An exam item with `profile_fill: {key, answer, values?}` leaves the
  session's path (`runner._path`, and the script) while it is unanswered and the profile holds a given
  answer for the key ("unknown", prefer not to say, is not one; with `values`, only those):
  `anima_animus.sex_at_birth` and `anima_animus.gender_identity` (`answer: true`: the profile value is
  put in at finish by `runner.by_exam`), `anima_animus.sex_now` (key `subject.gender_identity`,
  `answer: false`, `values` man and woman: routing step 4 answers first; for non-binary or unknown it
  is still asked),
  `raadsr.cover.gender` (key `subject.gender_identity`) and `raadsr.cover.age` (key
  `subject.birth.date`), both `answer: false`, each with `from`, the registry item it is derived from
  (`anima_animus.gender_identity`, `jyotish.birth_date`), which `modules/exams/build.py` reads from the
  registry's ask-once overlaps. `runner.consistency_responses` reads the session's own frozen
  `profile_fill` rows: an unanswered `answer: true` item gets the profile value under its registry id,
  an unanswered item with `from` gets it under the `from` id, marked `profile`. The ask-once overlaps
  derive the RAADS-R cover gender and age from them, and the check does not count their exams as taken
  (not in its comparisons, `items_answered` or `items_total`). There is no second list of these items in
  the server. A skipped row counts as not answered when `runner.by_exam` fills from the profile.
- **Not given yet.** A field the profile lacks, or holds as "unknown", is asked in the session (the
  routing form), and that answer is scored in that session. It is not written back to the profile:
  "About you" is where the two answers are given once. Nothing of a session flows back into the
  subject's intake.
- Answers stored in an open session keep their place on the path and are the ones scored.
- The SOI-R take carries its norm position (`extra.norm`: the row used and z per scale), read from
  the profile's `subject.*` keys (`docs/modules/soi-r.md`, Norms).

### 4.1 Local GeoNames geocoder (default)

`examrunner/geo.py` `GeoNamesLocal`, over a SQLite file built from GeoNames `cities1000` (every
place of 1000+ people), `admin1CodesASCII.txt` (region names) and `countryInfo.txt` (country
names). No network at request time.

- **Tables:** `places` (geonameid, name, asciiname, alternatenames, admin1 code and name, country
  code, ISO3 and name, population, lat, lon, timezone); `places_fts`, FTS5 over name, asciiname
  and alternatenames with the `unicode61 remove_diacritics 2` tokenizer.
- **Search:** case and accents folded; the last word is a prefix; exact name matches (name, ASCII
  name or an alternate name) first, then by population. "City, Region" and "City, Country": each
  part after the first must match the region (name prefix or code, e.g. `TX`) or the country
  (name prefix, ISO2, ISO3; `UK` is read as `GB`).
- **Zone:** the GeoNames row's `timezone`. timezonefinder serves only coordinates entered
  directly or by map pin.
- **Building the database** (about 165,000 places; too large to commit):

  ```sh
  cd server
  python3 -m examrunner.geonames_import build --db geonames.sqlite   # downloads, then builds
  python3 -m examrunner.geonames_import build --src DIR --db geonames.sqlite  # from files already in DIR
  ```

  With `MC_GEONAMES_BUILD` on (default) the server does the same at start when the file is
  missing. CI builds it once a month and caches it (`actions/cache`), then runs a smoke search.
- **Fixture:** `tests/fixtures/geonames/` holds the three files in the GeoNames layout for about a
  hundred places, used by `tests/test_geonames.py`. `python3 -m examrunner.geonames_import fixture
  --src DUMPDIR --ids tests/fixtures/geonames/ids.txt --out tests/fixtures/geonames` re-cuts it
  from a full download.
- The vendor geocoders (`nominatim`, `google`) stay as optional fallbacks (`MC_GEOCODER`).

### 4.2 Local time to UTC

`examrunner/birthtime.py`, on `zoneinfo` with the pinned `tzdata` package (used in preference to
the system copy, so every machine reads historic offsets alike). The tz rules come from the
Jyotish engine's `resolve_local` (`modules/jyotish/jyotish.py`), so the server and the engine agree.

- One reading: applied as is (`offset_source: tzdb`). Historic offsets come from the tz database,
  e.g. India +06:30 in 1942-45, British double summer time +02:00.
- Clocks moved back, the time occurred twice: `409 {reason: "ambiguous_local_time", candidates:
  [{fold, utc, utc_offset}], place}`. The client asks the subject and sends `fold` (0 the earlier,
  1 the later) → `tzdb_fold`.
- Clocks moved forward, the time never showed: stored with the offset before the change, flagged
  `time_check: "nonexistent"`, with `shifted_time` (the clock time that reading equals).
- `utc_offset` (`+05:30`) overrides the tz database (`manual`).
- The engine gets the IANA zone for a plain reading, else the applied offset as `--tz UTC±HH:MM`
  (the engine now takes fixed offsets).

## 5. Exams

- `GET /api/exams`: every definition in `modules/exams/defs/`, with the subject's item count.
- `POST /api/exam-sessions {exams: [...]}`: the sequence is `exams.sequence.administration()`,
  so ask-once suppression, merged wording and split responses (`part_b`) come from
  `modules/consistency/plan.py` and the decisions file. The session stores it at creation, and every
  row carries what is later read for it: wording, options, `registry`, `fills`, `profile_fill`,
  `show_if`, `order`, `prefill`, and the exam title, block title, instructions and display. The
  screens and the scorers' adapters (PASQ Basic order and `show_if`, the Anima / Animus routing block)
  read these rows, so a session is shown and scored by the definitions it was created with, whatever
  is rebuilt meanwhile (a session stored before rows carried them falls back to the current files).
- `GET …/next` gives one question: wording (merged wording when the planner merged it; the field
  label for fields), response type and options, block title and instructions, `part_b`,
  `prefill` (PASQ Basic poles from the primitive reading). Passed over: suppressed items,
  observer blocks, items whose `show_if` is not met, and `pasqbs` items until the subject has a
  primitive PAS reading (their `fills`).
- `PUT …/answers/{exam}/{item} {answer | skip: true, before_16?, op_id, client_at}`: records or
  changes one answer, checked against the options or type; a merged answer is also stored for each
  `answers_for` item, in the same transaction. Any asked subject item of the session is accepted,
  on the path or not; an unknown, observer or suppressed item is 404. The write is an upsert by
  session, exam and item. An `op_id` the stored row already carries is a replay: 200 with the
  stored row, nothing changed. Of two writes the later `client_at` wins; a write older than the
  stored one changes nothing and comes back with `superseded: true` and the stored value. The
  reply is `{saved: {exam, item, answer, before_16, skipped, revision, answered_at, client_at},
  superseded, session: {status, updated_at, progress: {answered, remaining, total}, frontier}}`.
  `revision` counts the changes of the stored value (a replay or an identical value does not
  count); the earlier values are not kept. A session that is not `open` gives 409 `{error,
  status}`. An item with `fills` (`pasqbs`) keeps with its answer the pole its wording was filled
  from (`answer.shown`, migration `0005_answer_shown.sql`: `{by, pole}`), and the PAS scorer reads that
  pole, not the profile's pole at finish.
- `POST …/answers:batch {ops: [{exam, item, answer | skip, before_16?, op_id, client_at}]}`: the
  ops in order, each on its own; the reply is `{results: [{op_id, ok, status, saved?, superseded?,
  error?}], session}`. A failed op (400, 404) does not stop the others; a closed session is 409 for
  the whole batch.
- `POST …/answers {exam, item, answer | skip: true, before_16?}`: the earlier route, now the same
  write (a revisit is allowed; `op_id` and `client_at` are optional, the server's time is used
  without one). It answers with the next question plus `saved`. As before, a closed session or
  an item that is not in the session is 400 here.
- `GET …/script`: every subject item with `asked: true` whose `fills` resolve, in sequence order,
  each as `next` presents it plus `show_if` and `state: {answered, skipped, answer, before_16,
  revision}`; items hidden by `show_if` are included. With `status`, `updated_at`, `cursor` and
  `frontier`. `GET /api/exam-sessions?status=open` lists the account's sessions (`all` for every
  status): `{sessions: [{session_id, exams, short_titles, status, progress: {answered, total},
  created_at, updated_at}]}`, newest `updated_at` first. `PUT …/cursor {exam, item, client_at}`
  stores the item on screen (204); an older `client_at` than the stored one is ignored, and a
  session that is not open ignores it.
- **The path and what an answer change does.** The path is the items the subject sees: asked,
  for the subject, `fills` resolvable, not filled from the profile (`profile_fill`, §4
  Demographics), and `show_if` met by answers of items that are themselves on the path. It is worked out from the stored answers each time. Changing an answer that a
  `show_if` reads (`orientation`; `pasqb` `primd1` to `primd3`) can hide answered items and show
  unanswered ones. The hidden answers stay in the store, so changing back restores them. They are
  not scored, not in `progress`, not given to the consistency check and not in
  `GET /api/me/export`. The first unanswered item on the path is the `frontier`. A skipped item
  counts as answered. `GET …/{sid}` gives `progress {answered, remaining, total}` on the path, and
  `updated_at` and `cursor`.
- **After Finish** the answers are locked.
- `POST …/finish`: while items on the path are unanswered it is 409 `{error, remaining}` and
  the session stays open. Otherwise it runs the consistency check and the pipeline (§6). Each flagged divergence
  with a ready prompt comes back in `follow_ups` (`id`, `text`), for the short text box; a
  scale-level prompt's percentage is given in words. `POST …/explanations {id, text}` stores the
  explanation as a new session record of that session in the profile (`consistency.explain` on its latest
  record) and appends the subject's consistency combined again from every finished session in the order they
  finished (§6), so the session keeps its place and a later session's comparisons stay current. The
  follow-ups and the explanations read the session's record from the profile (2026-12-13); only a session
  finished before records were kept is read from the copy on the session row.
- **dcs.5a / dcs.5b:** owner decision of 2026-12-10 (`rulings.json` `safety`, action `none`): no
  card, pause or interruption. The answer is recorded and scored like any other; the Borderline
  scorer raises `borderline.flags.self_harm_positive` and the write-up discusses it (writeup.md §4).

## 6. Pipeline

`examrunner/pipeline.py`, after `finish`:

Data moves forward only: each step reads the session's answers, the earlier stages' stored values
and the account's earlier finished sessions, and writes its own module. Nothing of a session is
written back into the subject's intake (`subject.*`, the account).

1. `consistency.check.run` on the registry-backed answers → this session's result. Its filled responses
   carry the ask-once answers to the scorers, in memory. The result is stored in the profile as the
   session's record (Da'at's session record, role `record`, id `consistency-record-<session>`: comparisons,
   divergences and ask-once record, no copy of the answers; `docs/design/essence.md` section 5); the copy on
   the session row (`exam_session.consistency`) is history: since 2026-12-20 (X21, statement 28) a new finish leaves it
   empty, and an old row is still read for a session finished before the records were kept (a finish whose record the
   profile could not keep still writes it, as the only copy). The profile's
   `consistency` take is the subject's, not the session's: `consistency.readings.combined` (today's
   `consistency.check.combine`) over the records of the account's finished sessions in the order they
   finished, this one last, written in the same transaction as the record. An overlap's comparison is the one from the latest session that compared
   it, with its divergence entry and any explanation; the scores (`consistency.score.<exam>`,
   `total`, `severity`) are computed again over those comparisons; the ask-once derivations are the
   latest per item. So a session supersedes a score or a divergence only for what it compared itself.
   The take's observation is this session's check's; `extra.sources` names the check each overlap was
   read from. Overlaps whose members were answered in different sessions are still not compared.
   When the check itself fails, `not_scored.consistency` says why, and the scorers run on the
   session's own answers (no ask-once fill), so the session still reaches `scored`.
2. Scorers, each through its Python entry point: `qcae.scoring.score` (with `ptarousal`),
   `raadsr.scorer.score` (on the check result), `soir.observe.build` (with the profile's values, for
   the norm position in `extra.norm`), `pas.observe.score` (Wechsler, and PASQ Primitive and Basic in
   one input), `anima_animus.scorer.score` (routing, TMF, stages, type modes), `aacs.scoring.score`
   (the AACS self form, `docs/modules/aacs.md`), then `borderline.scorer.score` on the `dcs`, `icd11bp`
   and `bollas` answers and the `paibor` exam's answers with the profile snapshot as its feeds. The
   Babylonian reading, and Jyotish when the time and place are known, run at birth-data time (§4).
3. Each output is appended to the profile store with observation id `<module>-<session>`; the
   store counts retakes. One scorer's error does not stop the others (`not_scored` in the reply).
   A scorer with too little to compute a reading from stores nothing, so the earlier reading stays
   current, and says so in `not_scored` (an AACS take with fewer than 5 of the 6 items: `not scored:
   fewer than 5 of the 6 items answered; the earlier reading stays current`). No score is shown.

**Earlier answers.** Borderline is re-scored after any session that scored a module once the profile
has a Borderline take (`MC_BORDERLINE_AUTO`), and QCAE scores `ptarousal` with it. When the session
lacks them, these read the account's earlier answers (groups in `pipeline.EARLIER_GROUPS`): `ptarousal`,
the PAI-BOR items, and each of the `dcs`, `icd11bp` and `bollas` blocks, each group on its own. Only
finished (`scored`) sessions are read, only answers visible on their path, and the group comes from the
most recently finished session whose set is complete (every item of the group on its path answered); when
none is, from the most recent one with any. An open or abandoned session is never read, and a newer
partial set does not hide a complete older one. So a re-score from a session without these items computes
the DSM, ICD-11, Bollas and PAI-BOR parts from the same answers as before; only the feeds move.

Since step 0b of the essence change (2026-12-13) each session's answers are read from the profile: from
the sphere's take of that session, or from its answer set. A session finished before the profile kept its
answers is read from the runner's copy, as before (`runner.earlier_answers` with the app's `_kept_answers`).

**What each take keeps** (step 0b, `docs/design/essence.md` sections 1.2, 1.3 and 5). Each take keeps
its answers as answer rows, filed under the sphere whose readings use them, by
`modules/profile/uprofile/registry/items.json`: PAS (PASQ and PASQB on the PASQ take, the Wechsler scores on
the Wechsler take, `pasqc` and `pasqbs` on the session's last take), Anima / Animus (routing and self
form; `type_modes`), Borderline (`dcs`, `icd11bp` and `bollas` items, PAI-BOR as given), RAADS-R (the 80
items; the cover stays in the side block). QCAE, SOI-R and AACS already kept theirs. The readings are still
stored beside them for now, so each later step can prove its readings equal the stored values.

- An answer filled from "About you" is a **pointer** to the observation that holds it, never a copy:
  `{"pointer": {"observation_id", "item", "via": "About you"}}`. So are the RAADS-R cover's gender and age,
  and an answer filled from another item of the session (`via`). The cover's gender points to the Anima /
  Animus answer when that exam was answered in the session (its raw answer), else to "About you"; the age's pointer
  goes to the birth date it is counted from, in the subject's record. The cover's own fields in the side block (`extra.cover`) still
  keep the gender, mapped to the cover's answer words, and the age beside the pointers, as before. They are values
  worked out from other answers, not copies of an answer, and no reading function makes them yet; they stay until
  one does (docs/design/essence.md, "Second copies, part one"). `registry/items.json` lists these pointers as the pipeline makes them.
- A group carried over from an earlier session is not copied either. The take's observation names where it
  came from: `carried_over` = `[{"instrument", "items", "from"}]` (`from` is null when that session is read
  from the runner's copy). Since X21 (2026-12-20) a take that carried the group over holds no copy of those answers in its side block; `carried_over` names where they are.
- `unanswered` = `{instrument: [codes]}`: the carry-over items the session showed and left unanswered. A
  later session uses it to find the latest complete set.
- `readings_version`: the version of the module's reading functions the take was scored under.
- **Answer sets** (role `responses`, observation `session`): `ptarousal` answered in a session with no
  QCAE take (`qcae-<session>-set`); `pasqc` and `pasqbs` in a session with no PAS take (`pas-<session>-set`,
  with `pasqbs_poles`), stored beside the supplements' key observations as before. An observer's answers
  handed to the Anima / Animus scorer come back as answer sets whose `rater` is `observer`, linked to the take.
- The AACS guard asks whether the reading function yields `aacs.continuum` from the take's answers (5 of
  6), not whether the take's values are empty. `clear_chart` treats a chart take as holding a reading when
  it keeps values or answers.

`pasqbs` and `pasqc` (in `borderline_pas`) go to `pas.observe.score` with the profile's current
PAS block: folded into the session's last PAS take, or, with no PAS take in the session, stored as
key observations so the current take keeps its values (`docs/modules/pas-scorer.md`, PASQ
supplements). The `pasqbs` poles are those stored with the answers (§5); answers stored before that
was kept use the profile's current poles. The PAS scorer runs before the Borderline scorer, so its
feeds see the new keys. Since group 5 (2026-12-20) the profile block the PAS scorer is handed (`prior`) is made again from
the stored takes (`Pipeline._pas_prior`, `descent.passage.shown_block`), because a new PAS take stores no
`pas.digit_symbol` or `pas.normal_level`; a session is stored with less only when the replay over the stored takes and the
session's answers gives what the scorer made (`descent.passage.session_exact`; if not, the log says
`pipeline.not_exact` and the session is stored as before). The removed keys are not stored, not even as key
observations, and the side block repeats no symbol the take holds. At a finish the session check's replay and, after the takes are stored, the readings table's refresh (below) each open the PAS take and so each work the readings out again; the PAS scorer's own call is the only one that scores the answers for the take (`test_pasqb_scoring_ignores_hidden_twin` counts that call alone).

**The readings table follows each write** (2026-12-20; `docs/modules/profile.md` §3.10). After a finish, a birth save, an
About-you save and an explanation, the server works that one subject's readings out again into the readings table
(`ProfileStore.refresh_readings`, `uprofile/readings.py`) so plain SQL can ask across profiles. It is a rebuildable copy that
no output reads. If the refresh fails, the request still succeeds, the failure is logged (`profile.refresh_readings`) and the
subject is marked stale in `w_meta`; `python3 -m uprofile rebuild-readings --stale` picks it up. It costs about 56 to 67 ms on
PostgreSQL and 33 to 43 ms on SQLite for a subject (measured twice; the refresh runs inside the request, so the table is fresh when a finish returns).

## 7. Outputs

Screens get words. The JSON export may carry scores (owner decision).

| Route | Gives |
|---|---|
| `GET /api/me/profile` | which modules the profile holds, observed when, items answered, takes. No values |
| `GET /api/me/insights` | the insights engine on the gathered profile: title, group, text, actions, timing, symbols, unlock counts. No strength, rank, fidelity, inputs or basis |
| `GET /api/me/writeup[?format=md\|html]` | the write-up (`modules/writeup`) as JSON blocks, Markdown or HTML |
| `GET /api/me/export` | everything, format `matrixconformity-export/2`: the profile snapshot (schema-valid) and the loose one (schema_version 2: each take with its answers and side block, earlier takes too, and the answer sets), `readings` (every reading of the gather worked out at its passage, with value, home, station, passage, route and whether the take stored it), the full insights result, the write-up, birth data and every answer; `journal`, every journal entry, when there are any (§13) |
| `GET /api/me/scene` | the soul viewport's scene: `visualizer.resolver.resolve` on the schema-valid snapshot, without its `explain` and `unresolved` lists. Render parameters for the renderer, not text for the screen. `armillary` is the subject's own chart sphere, computed from the birth record with the headless Astrolog (`modules/visualizer/astrofait/chart_sphere.py`) and cached per birth; it is null when there is no birth time, no `MC_ASTROLOG`, or the run fails (logged as `astrofait.sphere`, never a 500). `sky.observer` is the birth place `{lat, lon, tz}`, for the renderer's real Sun; `style.time_of_day` and `style.armillary` are the palettes of the hour and the landmark's look (docs/visualizer/style.md 7) |
| `GET /healthz` | `{ok, db, profile_db}`: both stores answer; 503 when one does not. No sign-in |

`?as_of=YYYY-MM-DD` reads the profile as of that date. Without it, insights, the write-up and the scene
read the profile on the account's local date (§13). Outputs read the profile through the Yesod
gather (`descent.descend()` via `writeup.source.gather`). The gather input is the store's loose
export, so keys the schema does not admit yet (`borderline.flags.self_harm_positive`) reach it.

## 8. Tests (CI step "Exam runner backend")

- `test_oidc.py`: Google and Apple with locally generated RSA keys and a fake network: valid
  token, wrong audience, issuer, nonce, expired, wrong key, `none` and HS256, state reuse, key
  rotation, the code flow with PKCE, Apple's form POST and client secret, the dev login flag.
- `test_geo.py`: Nominatim and Google response parsing on a fake network, the static provider,
  timezonefinder.
- `test_geonames.py`: the import (tables, FTS5 tokenizer, zip input, fixture cut), search ranking,
  prefix, accent folding, alternate names, "City, Region" / "City, Country"; local time to UTC
  (fall-back ambiguity, spring-forward gap, manual offset, historic offsets in 1940s Europe and
  India 1945); the birth route over the fixture (geonameid, ambiguity → fold, gap, map pin,
  manual offset to the engine, the stored `subject.birth.*` keys).
- `test_exam_flow.py`: changing and skipping answers, merged and `part_b` answers, branch changes
  that hide answers (progress, scoring, export), replays, batches, older writes, the closed
  session, Finish with items left, the open-session list, the cursor, the script, an expired
  sign-in, migration 3 on an older store, concurrent writes, and that the profile values are read once inside one call that writes answers and
  are not kept after the call (docs/modules/profile.md, section 3.11).
- `test_scene.py`: `GET /api/me/scene` with the chart sphere: attached from the birth record
  (birth moment in UTC, the cache directory), `sky.observer` from the birth place, null without
  Astrolog, without a birth time, with a failing or missing binary (logged, no 500); with the
  headless Astrolog built, the real sphere (the example chart equals `sphere.sample.json`), its
  cache file named by the birth hash, and another birth giving another sphere.
- `test_e2e.py`: over a real socket: dev login → birth data (static geocoder, Jyotish stub) →
  the full QCAE → profile → insights → write-up (JSON, Markdown, HTML) → export.
- `test_e2e.py` `LiveUI`: the calls `ui/prototype/js/live.js` makes, in its order: the UI, the
  renderer and the shaders served from the same origin with JavaScript MIME types, path traversal
  refused, `/healthz`; owner access (dev login off) → `/api/me` → place search and a chosen
  candidate → birth data → exam list → QCAE and SOI-R in one session with a skip → finish →
  divergence follow-ups (no percentages) and an explanation → insights, write-up (JSON, Markdown),
  scene (no `explain`; `sky.observer`, `armillary`, `style.time_of_day`), profile, export → logout. Then the owner rate limit (429 even with the
  right passphrase, `Retry-After`) and the log file (stages present, run ids, no personal data).
- `test_demographics.py`: `PUT /api/me/demographics` (validation, `GET /api/me` from the profile, no
  account copy), the keys beside the birth take, the five items off the path, the filled
  `anima_animus.input.*`, the RAADS-R cover gender and age derived, the SOI-R norm row from the identity
  and from the sex at birth, an in-session answer scored and not written back, an open session keeping
  its stored answers, the account columns of an earlier store moved to the profile once, a short AACS
  take reported in `not_scored`, and a future birth date refused.
- `test_data_chain.py` (docs/audit/data-chain/review.md): a Borderline re-score keeps the item-derived
  parts (1); consistency combined across sessions, and an explanation of an earlier session keeping a
  later one's scores (2); earlier answers only from finished sessions and complete sets (4); a failing
  check not stopping the scorers (5); birth data written to the profile first, a refused write
  changing nothing, every reader on the profile (8); the frozen sequence read instead of the current
  definitions (9); the answers given once injected from the session's `profile_fill` rows (11);
  `pasqbs` scored with the pole shown (14).
- `test_logging.py`: the logging helper (docs/modules/logging.md).
- `test_storage.py`: the runner's store (versioned migrations, views, WAL and foreign keys, a
  store from before migrations adopted), the generated owner passphrase (printed once, only the
  hash kept, not in the log, `serve` without a hash), `backup` → `restore` → `query` →
  `export-bundle` → `import-bundle` from the command line, and, with `UPROFILE_TEST_PG` set, the
  whole HTTP flow of `test_e2e.py` with both stores on PostgreSQL.
- `test_babylonian.py`: the Babylonian reading on every birth, on the Babylonian stub's recorded
  charts: date only (level `date`, confidence 0.40), date and place (`date_place`, 0.45), place
  omitted or `{}`, a time without place; full Seattle data (Jyotish and the Babylonian reading at
  `full`, 0.55, `charts: ["jyotish", "babylonian"]`, both in the gather, `BAB-*` and `JY-*` insights);
  a full submission after a date-only one (both readings gathered, the latest Babylonian take full,
  the write-up's Babylonian section after Timing); a date-only submission after a full one (a
  Babylonian take at `date`, the Jyotish chart cleared); the engine arguments; validation; the driver not
  configured; an unrecorded chart failing softly; the configuration.
- `test_birth_time.py`: the source, version and history on the birth routes; the time route, its default
  uncertainty, the count of agreeing sources, 404, 400 and 409; the day card made again with the new
  version; the list of changes, on two sets of chart values because the stubs know one time for each
  recorded birth; migration 0007 on a store that has a birth row.
- `test_pipeline.py`: all nine exams scored into the store, ask-once, divergence follow-up and
  explanation, the self-harm items, answer checks, retakes, account isolation.
- `test_hosting.py`: the server behind a host: the port from `PORT` (`MC_PORT` wins, 8750 by default,
  `run.sh` and the codespace pin 8750), `MC_PUBLIC_URL` as the redirect base, no `Set-Cookie` on any
  sign-in (guest, owner, the OAuth callback's 303), `Cache-Control: no-store` on the 303, the static 302
  and the API, the owner rate limit per `X-Forwarded-For` address with `MC_TRUST_PROXY` and per
  connection without it, `/healthz` 200 and 503.
- `test_pg_hosting.py`: the hosted URL forms (session pooler, transaction pooler, direct, with `sslmode`)
  through libpq's parser; with `UPROFILE_TEST_PG`, the app surviving connections the server ends, a
  connection lost inside a transaction refused until rollback, no server-side prepared statements; with
  `UPROFILE_TEST_PG_TLS` (`tools/local_pg.sh start --ssl`), the app on `sslmode=require` with both stores'
  connections encrypted.
- `test_vercel_layout.py`: the hosted layout locally: `tools/vercel_standin.py` (the site from
  `tools/build_site.sh` and the routes of `vercel.json`) in front of the server, `tests/browser/vercel_layout.js`
  in headless Chromium through guest sign-in, birth data, one SOI-R exam, insights, the write-up and its
  download, the soul (renderer and six shaders from the site's origin), the export; no score on screen,
  every `/api/` call to the site's origin; repeated on PostgreSQL with `UPROFILE_TEST_PG`; skipped without
  Node and its playwright package.
- `test_daily.py`: the `today` payload, the time zone stored and refused, the local date behind the UTC
  date, this evening's entries kept in the outputs, the settings and their errors, the session renewal, the
  daily tables on a fresh store. "Now" is pinned through `clock` in `server/examrunner/app.py`.
- `test_sky.py`: both day cards on the stub drivers' recorded day 2026-12-10: their shape, words only, no
  omens, Babylon without a birth record, 400, 409 and 503, the card kept for the day and made again when the
  birth record changes.
- With `UPROFILE_TEST_PG` and `UPROFILE_TEST_PG_ALL=1`, every app the tests build keeps both stores in a
  fresh PostgreSQL database (`tests/helpers.py`), dropped when the run ends; the SQLite backup test is
  skipped there.

## 9. Assumed here (proposed)

- Routes, payloads and the session flow above; observation ids `<module>-<session>`.
- The Borderline composite is re-scored after any session once a profile has one.
- `subject.birth.*` key names (`date`, `time`, `place`, `lat`, `lon`, `tz`,
  `time_uncertainty_min`, and `geonameid`, `utc`, `utc_offset`, `offset_source`, `time_check`).
  The registry admits them through `subject.*`. The pipeline's birth take carries every key the
  entry has (a missing one is absent), so a new entry replaces the old one; a key that an earlier
  version stored as a key observation gets a null key observation when the new entry lacks it. An
  entry without a computed chart (time unknown, engine not set up or failed) stores a Jyotish take,
  and without a computed Babylonian reading a Babylonian take, with no values over an earlier one.
- The geocoder's first hit is used for a bare query; the UI should offer the candidates and send
  `{geonameid}`.
- A non-existent local time is read with the offset before the change.
- Scale-level divergence prompts: below a third of the range "toward the low end", above two
  thirds "toward the high end", else "in the middle".

## 10. Decisions for the owner

1. The observer polarity form (`anima_animus.polarity_observer`) is not offered: it needs a way
   to invite an observer (a link with its own token). Build it?
2. `pasqbs` and `pasqc` are scored by `modules/pas/supplement.py` (proposed scoring; decisions in
   `docs/modules/pas-scorer.md`, PASQ supplements).
3. Default geocoder: local GeoNames (owner decision); Nominatim and Google remain as fallbacks.

## 11. The whole app: live UI and deployment

**One command, locally:** `./server/run.sh` (from the repository root), then open
http://127.0.0.1:8750/. It installs `requirements.txt` when a package is missing, keeps every store
in `server/data/` (`MC_DATA_DIR`), enables the development login (`MC_DEV_LOGIN=1`; set it to `0`
to hide it), guest access (`MC_GUEST_LOGIN=1`) and owner access (the default hash, §3.1, unless
`MC_OWNER_PASS_HASH` is set), and on first start downloads and builds
the GeoNames database (`--offline` uses the test fixture instead). Any variable already set wins.
Without `MC_JYOTISH_DRV` and `MC_JYOTISH_EPHE` birth data is stored but no Jyotish chart is computed; the
real driver needs the Swiss Ephemeris files (`docs/modules/jyotish.md`). The script builds the
Babylonian driver the same way (`modules/babylonian/build.sh`) and sets `MC_BABYLONIAN_DRV`. It also
builds the headless Astrolog when it is missing (g++ and make) and sets `MC_ASTROLOG`, so the soul
viewport's armillary is the subject's own chart sphere.

**Same origin.** With `MC_SERVE_UI` on, `GET /` redirects to `/ui/prototype/live.html`; the server
serves `ui/prototype/` and `modules/visualizer/{renderer,shaders}/` under the same URL paths as in
the repository, so the prototype's relative path to the renderer holds. Nothing else is served;
`..` and anything outside those folders is 404. No CORS setting is needed.

**Live mode** (`ui/prototype/live.html`, `js/live.js`; the demo `index.html` is unchanged and links
to it): sign-in (Google and Apple when configured, owner access, the development login when on),
birth data with the GeoNames place search (candidates as you type; a GeoNames candidate is sent as
`{geonameid}`, a vendor geocoder's as `{query: name}`; the repeated-hour question when the server
answers 409; time and place optional, with "I don't know the time" and "I don't know the place";
the stored record shows "Charts: Jyotish and Babylonian" or "Chart: Babylonian (date only | date
and place)" from the reply's `charts`, `chart` and `chart_level`), the exam list, the runner (one question at a time, option buttons or a typed answer,
"I don't know" where allowed, the split part B, skip; questions answered once are not asked again),
the divergence text boxes after finish, then insights, the write-up (Markdown and HTML downloads),
the soul viewport (`/api/me/scene` through `window.Soul.embedRenderer`, `ui/prototype/js/soul.js`)
and profile and export (the JSON download). No score is shown; the export file carries them.
The bearer token is kept in `localStorage`; a redirect sign-in returns it as `#token=…`.

**Deployment.** `server/Dockerfile`, built from the repository root:

```sh
docker build -f server/Dockerfile -t matrixconformity .
docker run -p 8750:8750 -v mc-data:/data -e MC_PUBLIC_URL=https://app.example \
  -e MC_OWNER_PASS_HASH='pbkdf2_sha256$600000$…' matrixconformity
```

The image listens on `0.0.0.0:8750` (or the host's `PORT`), keeps both stores in `/data` (`MC_DATA_DIR`; mount a
persistent volume), has the GeoNames cities1000 database built in (`--build-arg GEONAMES=0` skips
it) and the headless Astrolog compiled in its own build stage (`/app/bin/astrolog`, `MC_ASTROLOG`;
chart spheres cached in `/data/spheres`), logs JSON lines at INFO to stderr, runs as an unprivileged user and checks `/healthz`. Set
`MC_PUBLIC_URL` to the public origin (the OAuth redirect URIs and the post-sign-in redirect are
built from it), `MC_TRUST_PROXY=1` behind a reverse proxy that sets `X-Forwarded-For`, and the
Google and Apple variables (§2) once those credentials exist. TLS is the proxy's or the platform's.

**Hosted proof of concept (`docs/DEPLOY.md`).** Vercel serves the static site that
`tools/build_site.sh` assembles (the page, the renderer and its shaders, at the repository paths) and
forwards `/api/*` to the container through the route in `vercel.json`, whose destination is the Vercel
setting `MC_API_ORIGIN`. Page and API share one origin, so `MC_CORS_ORIGINS` stays unset and the page's
relative `/api/` calls (`window.MC_API_BASE` empty) need no build step. The container runs this image
with `MC_DB` and `MC_PROFILE_DB` on Supabase's session pooler (§12), `MC_PUBLIC_URL` set to the Vercel
address, `MC_TRUST_PROXY=1`, and exactly one instance: the finish guard (which sessions are being
finished), the owner rate limit and the birth lock live in the process's memory. The birth lock lets one
birth change run at a time, and a sky card waits for it. Sign-in is a bearer token in the
`Authorization` header; the server sets no cookie, so no cookie flags are involved. Every API answer, the
sign-in callback's 303 (which carries the token) and the static 302 send `Cache-Control: no-store`, since
Vercel may cache rewritten answers that allow it. `/healthz` answers 503 when a store does not answer.
The image builds the Jyotish driver, the Babylonian driver (with its star file) and the headless Astrolog
in one build stage, runs each once on the real ephemeris, and sets `MC_JYOTISH_DRV`, `MC_JYOTISH_EPHE`,
`MC_BABYLONIAN_DRV`, `MC_BABYLONIAN_EPHE` and `MC_ASTROLOG`; it installs `requirements-pg.txt` (psycopg),
listens on `MC_PORT`, else `PORT`, else 8750, and its health check follows the same port.
`tools/vercel_standin.py` stands in for Vercel locally, and `tests/test_vercel_layout.py` drives the whole
flow through it in headless Chromium (`MC_TEST_API_ORIGIN` points it at a running container instead).

**Storage: SQLite on a persistent volume now, PostgreSQL ready (§12).** One instance (the SQLite
stores are files with in-process locks), `/data` on a volume, `python -m examrunner backup` for
copies. At launch, set `MC_DB` and `MC_PROFILE_DB` to a `postgresql://` URL (they may be the same
database) and move the data with `export-bundle` / `import-bundle`; GeoNames is rebuilt there.

## 12. Storage

Both stores open through one adapter (`modules/profile/uprofile/adapter.py`; design and SQL
details: `docs/modules/profile.md` §3.4-3.9). A path is SQLite, opened with WAL,
`synchronous=NORMAL`, foreign keys and a busy timeout; a `postgresql://` URL is PostgreSQL
(`pip install -r requirements-pg.txt`, psycopg 3.3.10).

**PostgreSQL status (2026-12-13).** Run on a real server (PostgreSQL 16.15, `tools/local_pg.sh`): the
PostgreSQL tests pass (`test_storage.EndToEndPostgres`, `test_pg_hosting`, the profile store's
`test_durable.Postgres`), and so do the whole server and profile suites with every test's stores on
PostgreSQL (`UPROFILE_TEST_PG_ALL=1`; tests about the SQLite file itself are skipped there). The URL is
passed to libpq as it is, so its parameters go in the query string. For Supabase use the session pooler
(IPv4 on every plan, port 5432, user `postgres.<project-ref>`):
`postgresql://postgres.<ref>:<password>@aws-<...>.pooler.supabase.com:5432/postgres?sslmode=require&keepalives=1&keepalives_idle=30`.
`sslmode=require` was tried against a server that admits the user only over TLS. A connection the
database ends (a pooler or database restart) is reopened on the next statement when no transaction was
open; a transaction that loses its connection fails and the connection refuses statements until
`rollback()`. Statements are never prepared on the server (`prepare_threshold=None`), so the
transaction pooler (port 6543) works as well. The runner store holds one connection for the life of the
process, and so does the profile store on PostgreSQL (`pipeline.ProfileStore`, one connection for the
process, each use ending in a rollback so no transaction stays open between requests; a use opened while
another is open, such as a read inside a batch, gets a connection of its own; SQLite opens one per use).
Saving birth data uses the store 4 or 5 times, changing the birth time 9 times, finishing an exam 11, the export 4. Each use used to re-write the
key registry (418 statements); it is skipped when axes.json and the tree's ruling are unchanged (a
hash in `store_meta`, key `registry`; the hash covers the whole of axes.json, so a change to `held` or
`passages` also makes one more sync). On PostgreSQL the server makes that check once, when it starts, so
an edit to axes.json takes effect at the next restart (SQLite checks at every use). Each statement still crosses the network, so the database belongs in
the container's region. The runner's schema is the numbered migrations in
`server/examrunner/migrations/`, tracked in `runner_schema_migration` (the profile store's in
`schema_migration`); a store made before migrations were tracked is adopted. Every statement is in
the SQL both databases share (`INSERT … ON CONFLICT … DO UPDATE` replaced `INSERT OR REPLACE`).
Writes that belong together are one transaction: an account and its identity, an answer and the
answers it fills, each pipeline stage's observations.

| Command (from `server/`) | What it does |
|---|---|
| `python -m examrunner backup [--dest DIR]` | Online copy of both SQLite stores with SQLite's backup API, integrity-checked, into `<data dir>/backups/<UTC time>/` with a manifest of SHA-256 checksums |
| `python -m examrunner restore DIR` | Checks the checksums, then puts both stores back (stop the server first) |
| `python -m examrunner export-bundle -o DIR` | Both stores as a lossless JSONL bundle with the registry and checksums |
| `python -m examrunner import-bundle DIR` | Loads a bundle into empty stores, SQLite or PostgreSQL (`MC_DB`, `MC_PROFILE_DB`) |
| `python -m examrunner query [--runner] …` | Read-only SQL or named questions over the views: the profile store's `v_current`, `v_history`, `v_item_answer`, `pivot_<module>` …; with `--runner`, `v_answer` and `v_exam_session` |

The GeoNames place database is reference data: rebuilt (`geonames_import build`), not backed up
or bundled. Its PostgreSQL form (`tsvector` with `unaccent`) is in `docs/modules/profile.md` §3.8.

## 13. The day: local date, Today and the sky cards

The shapes are in `docs/design/daily-loop-api.md` section 2. Code: `server/examrunner/daily.py` (date,
settings, Today) and `server/examrunner/sky.py` (the two cards).

| Route | Gives |
|---|---|
| `GET /api/me/today[?tz=Area/City]` | local date, zone, soul stage, one line for each sky card, at most one nudge, settings. A valid `tz` is stored; an unknown one is 400. A later phase adds its key in `today` in `daily.py` |
| `PUT /api/me/settings` | `tz`, `home_place` (a place as the birth route takes it, or null) and `presentation` (`cards`, `list` or null). A field left out stays. 400, 422 or 502 change nothing |
| `GET /api/me/sky/babylonian[?date=]` | the day's sky in words. No omens |
| `GET /api/me/sky/jyotish[?date=]` | running periods, Saturn, the nine grahas at noon, signs counted from birth, and the timing insights that hold on the date. 409 `birth_time_and_place_needed` without a birth time and place |

Either card is 503 `engine_unavailable` when its driver is not configured or cannot work out that sky, and
Today then says `ready: false` with that reason. A bad `date` is 400.

**The local date** is the date now in the account's zone, UTC when none is stored. Observations are stamped
with the UTC date. When the local date is behind it, the outputs still read what was observed this evening:
they move the observation dates back on their own copy (`snapshot_on` in `server/examrunner/daily.py`).
The export's profile is not changed.

**The soul** is Da'at's emergence stage name (`membrane` shows as "Membrane"), null with an empty profile.
It moved since yesterday when the name differs from the one the profile gave at the instant the person's local
yesterday began. **The nudge** is the first of these that applies: no birth data (`BIRTH-DATA`), the two
"About you" answers missing (`ABOUT-YOU`), the highest-ranked next-step insight.

**The garden.** Where `server/examrunner/garden.py` is there, Today adds its meters and maxim under `garden`,
and it is told when an account's time zone is first set.

**The export** also carries `settings`, `birth_history` (as the history route gives it) and `activity`.

**The place** of a card is the home place, else the birth place, else Babylon, rounded to 0.1 degree. Times
on a card are in the account's zone. With no place the Babylonian engine reads the date at Babylon, with no
sunset time. The sunset's note names the place, and the account's zone when the place is in another. A date
that no listed period covers has no timing insights.

**Stored** (migration 0006): the account's `tz`, home place and `presentation`, and three tables.
`sky_cache` holds the part everyone shares (scope, place and zone, date, version of `sky.py`'s cache).
`daily_card` holds an account's card for a date and kind as first shown. It is made again when the birth
record, the place or the zone changes: its `birth_version` column holds a hash of the three. The card's
`birth_version` is the version of the birth record, or null without birth data. `activity` gets one row for each day, kind
and card date when a card is opened.

## 14. Journal

The person writes a journal in the app and can bring older notes into it. The entries are kept in the same
database as the accounts (tables `journal_entry` and `journal_token`, migration 10), so they are backed up and
moved with everything else. The code is `server/examrunner/journal.py`.

| Route | Does |
|---|---|
| `POST /api/me/journal` | keeps one entry: `{text, title?, at?, op_id?}`. `at` is when it was written. Sending the same `op_id` twice keeps one entry |
| `GET /api/me/journal[?q=words][&offset=n]` | 50 entries, newest first; with `q`, only those holding every word, each word matched from its start, without case or Latin accents, the same on SQLite and PostgreSQL. The first 500,000 bytes of an entry's distinct words are searched |
| `DELETE /api/me/journal?id=n` | removes one entry |
| `POST /api/me/journal/import` | brings notes in: `{files: [{name, data, modified?}]}` (data is base64; a ZIP is unpacked), or from a Shortcut `{text, title?, date?}` or `{entries: [...]}`. The same note sent twice is kept once. The answer says how many were added, how many were already there, and what was left out and why |
| `GET`, `POST`, `DELETE /api/me/journal/tokens` | list, make and revoke (`?id=n`) import tokens |

**Import tokens.** An import token is for an Apple Shortcut, which cannot sign in. It opens the import route and
nothing else. It is shown once, when it is made; only its hash is stored. It works until it is revoked. The
import route is the one place where the account is not read through `authenticate()`.

**Size.** The import route takes a request of up to 32 MB (about 23 MB of files), because a Takeout ZIP is far
larger than the 256 KB every other route takes. A ZIP may unpack to 256 MB.

**Time.** Entries are shown in the account's time zone. It is UTC until the account has one (§13). The one
place that reads it is zone_of in `server/examrunner/journal.py`. An imported note that carries its own zone or
offset keeps it (Day One, Markdown front matter).

**Kinds.** Each entry is `written` (in the app), `import`, `explanation` or `reflection`. An explanation of
answers that disagree is also kept as an entry. Answering the same question again replaces it. Other parts of
the server add entries with add_entry in `server/examrunner/journal.py`.

**What the profile gets.** After an entry is added or removed, the profile gets three figures from the written and
imported entries: `journal.entries_count`, `journal.words` and `journal.span_days`. No entry text goes to the
profile. Nothing reads what the writing says yet.

**Export and deletion.** `GET /api/me/export` lists every entry under `journal`. Import tokens are not in it. The
server has no account deletion route yet. When an account row is deleted, the database deletes its entries and
tokens with it.

**In the app.** The Journal screen (`ui/prototype/js/live/journal.js`) keeps a new entry on the device first and
sends it when it can, so an entry written without a connection is not lost. Bringing in files needs a connection.

## 15. Reflection

`GET /api/me/reflection/today` and `POST /api/me/reflection` (`server/examrunner/reflection.py`): today's guided
exercise, and keeping a completed one as a journal entry of kind `reflection`. The shapes and what the screen does
are in `docs/modules/reflection.md`, "The route and the screen".

The journal screen also shows the open conflicting-answer prompts at its top (`ui/prototype/js/live/reflect.js`).
It reads `GET /api/me/prompts` and shows nothing while the server has no such route. Each answer goes to
`POST /api/exam-sessions/{sid}/explanations` through the journal's outbox.

## 16. Install and reminders

The page installs as an app, and one reminder a day can be sent at a time the person chooses. How the app, the
worker and the reminders work: `docs/modules/reminders.md`. The code is `server/examrunner/push.py`; the tables
are `reminder` and `push_subscription` (migration 12).

| Route | Does |
|---|---|
| `GET /api/me/reminder` | `{at, on, saved, tz, vapid_public_key, subscriptions}` (`saved`: a choice has been made); counts as a visit |
| `PUT /api/me/reminder` | `{at?: "HH:MM", on?: true}`; answers as the GET does |
| `GET /api/me/reminder.ics` | a calendar file with a daily event at that time |
| `POST /api/me/push-subscriptions` | `{endpoint, keys: {p256dh, auth}, channel?}` (a browser's `PushSubscription.toJSON()`), or `{channel: "apns" or "fcm", endpoint}` |
| `DELETE /api/me/push-subscriptions` | `{endpoint}` |

A subscription belongs to the account that last subscribed that device. `GET /api/me/export` carries the setting
and the subscriptions, without their keys, under `reminder`; both are deleted with the account row.

| Variable | Default | Meaning |
|---|---|---|
| `MC_VAPID_PUBLIC_KEY` | unset | the Web Push public key the page subscribes with; unset: the page offers the calendar file |

## 17. The Homunculus

His lines and the conversation with him. How it works, and the settings: `docs/modules/homunculus.md`. The code is
`server/examrunner/homunculus.py`; the tables are `conversation`, `conversation_message`, `conversation_memory` and
`usage_ledger` (migration 11), with two columns on `account`: `homunculus_name` and `insights_seen`.

| Route | Does |
|---|---|
| `GET /api/me/homunculus/today[?done=hand,reveal][&seconds=4.2,9,3]` | his lines for this point of the day |
| `POST /api/me/homunculus/messages` | one turn: `{text, conversation_id?, stream?}`. Without `conversation_id` a new conversation starts. The answer is `{status, counted, text, sources, conversation_id, draught}`; `text` and `sources` only when there is a reply. 429 with `status: "out"` when the draught is out, 409 when the conversation has ended, 404 when it is not the account's. A scripted answer is `{status: "scripted", counted, resources, ended, referral_card, tokens_in, tokens_out, conversation_id, draught}`, with no `text` |
| `GET /api/me/homunculus/conversations` | the 50 newest conversations with their messages, the folios (`memory`), the draught `{size, left}` and his name. A conversation that a scripted answer ended also has `resources` |
| `DELETE /api/me/homunculus/conversations?id=n` | removes a conversation and what was kept from it |
| `DELETE /api/me/homunculus/memory?id=n` | removes one folio |
| `PUT /api/me/homunculus/name` | `{name}`, up to 40 characters; empty takes it back |
| `POST /api/me/homunculus/insights-seen` | the insights of this moment have been seen |

**Streaming.** With `stream: true` the answer to a message is chunked JSON lines (`application/x-ndjson`): one
`{"text"}` for each word of the reply, then one `{"done"}` holding the whole answer. A handler asks for this by
returning `{"_stream": <strings>, "_type": <content type>}` as its body.

**Export and deletion.** `GET /api/me/export` gives his name, every conversation and the folios under `homunculus`.
The usage ledger is not in it. An account with an empty profile gets the export too: `profile`, `profile_loose`,
`readings`, `insights` and `writeup` are null. When an account row is deleted, the database deletes all of it.
