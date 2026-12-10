# Exam runner backend (server/)

An HTTP API that the UI prototype (`ui/prototype`) can drive: sign-in, birth data, exams with
ask-once and split responses, scoring into the Universal Profile, and the outputs (insights,
write-up, JSON export). Status: proposed.

```sh
cd server
pip install -r requirements.txt
MC_DEV_LOGIN=1 python3 -m examrunner serve          # http://127.0.0.1:8750; first start builds geonames.sqlite (§4.1)
# offline, on the test fixture's places:
python3 -m examrunner.geonames_import build --src tests/fixtures/geonames --db geonames-fixture.sqlite
MC_DEV_LOGIN=1 MC_GEONAMES_DB=geonames-fixture.sqlite python3 -m examrunner serve
python3 -m unittest discover -s tests -t . -v       # what CI runs
```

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
| `MC_HOST`, `MC_PORT` | `127.0.0.1`, `8750` | listen address |
| `MC_PUBLIC_URL` | `http://host:port` | base of the default redirect URIs |
| `MC_DB` | `examrunner.sqlite` | the runner's store: accounts, sign-in sessions, birth data, exam sessions, answers |
| `MC_PROFILE_DB` | `profile.sqlite` | the Universal Profile store (`modules/profile`) |
| `MC_UI_URL` | unset | after a redirect sign-in, send the browser to `MC_UI_URL#token=…`; unset: the callback answers JSON |
| `MC_CORS_ORIGINS` | none | comma-separated origins allowed to call the API from a browser (`*` for any) |
| `MC_SESSION_DAYS` | 30 | sign-in session lifetime |
| `MC_DEV_LOGIN` | off | `1` enables `POST /api/auth/dev` (no provider; for local work and CI) |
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
- Sessions: a random bearer token, stored as its SHA-256.

## 4. Birth data

- `GET /api/geocode?q=&limit=` (default 8, at most 20) → candidates `{name, lat, lon, tz,
  geonameid, country_code, city, region, country, population, source}`; `name` is "City, Region,
  Country".
- `PUT /api/me/birth {date, time | null, time_uncertainty_min?, place, fold?, utc_offset?}`, where
  `place` is `{geonameid}` (a chosen candidate), `{query}` (first hit) or `{name?, lat, lon}`
  (entered directly or by map pin; zone from `MC_TIMEZONE`).
- The local time is read as UTC (§4.2); the record is stored, a `subject.birth.*` observation is
  appended (Keter) and, when the birth time is known and the driver is configured, the Jyotish
  engine runs and its output is ingested (`--kind jyotish`, with the birth-time uncertainty).
- Stored and returned: `place_name`, `lat`, `lon`, `tz`, `geonameid`, `utc`, `utc_offset`,
  `offset_source` (`tzdb`, `tzdb_fold`, `manual`), `time_check` (`ok`, `ambiguous`,
  `nonexistent`, `manual`).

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
  `modules/consistency/plan.py` and the decisions file.
- `GET …/next` gives one question: wording (merged wording when the planner merged it; the field
  label for fields), response type and options, block title and instructions, `part_b`,
  `prefill` (PASQ Basic poles from the primitive reading). Passed over: suppressed items,
  observer blocks, items whose `show_if` is not met, and `pasqbs` items until the subject has a
  primitive PAS reading (their `fills`).
- `POST …/answers {exam, item, answer | skip: true, before_16?}`: checked against the options or
  type; a merged answer is also stored for each `answers_for` item.
- `POST …/finish`: runs the consistency check and the pipeline (§6). Each flagged divergence
  with a ready prompt comes back in `follow_ups` (`id`, `text`), for the short text box; a
  scale-level prompt's percentage is given in words. `POST …/explanations {id, text}` stores the
  explanation (`consistency.explain`) and appends the updated consistency observation.
- **dcs.5a / dcs.5b:** owner decision of 2026-12-10 (`rulings.json` `safety`, action `none`): no
  card, pause or interruption. The answer is recorded and scored like any other; the Borderline
  scorer raises `borderline.flags.self_harm_positive` and the write-up discusses it (writeup.md §4).

## 6. Pipeline

`examrunner/pipeline.py`, after `finish`:

1. `consistency.check.run` on the registry-backed answers → `consistency` observation; its filled
   responses carry the ask-once answers to the scorers.
2. Scorers, each through its Python entry point: `qcae.scoring.score` (with `ptarousal`),
   `raadsr.scorer.score` (on the check result), `soir.observe.build`, `pas.observe.score`
   (Wechsler, and PASQ Primitive and Basic in one input), `anima_animus.scorer.score` (routing,
   TMF, stages, type modes), then `borderline.scorer.score` on the `dcs`, `icd11bp` and `bollas`
   answers with the profile snapshot as its feeds. Jyotish runs at birth-data time (§4).
3. Each output is appended to the profile store with observation id `<module>-<session>`; the
   store counts retakes. One scorer's error does not stop the others (`not_scored` in the reply).

`pasqbs` and `pasqc` (in `borderline_pas`) go to `pas.observe.score` with the profile's current
PAS block: folded into the session's last PAS take, or, with no PAS take in the session, stored as
key observations so the current take keeps its values (`docs/modules/pas-scorer.md`, PASQ
supplements). The PAS scorer runs before the Borderline scorer, so its feeds see the new keys.

## 7. Outputs

Screens get words. The JSON export may carry scores (owner decision).

| Route | Gives |
|---|---|
| `GET /api/me/profile` | which modules the profile holds, observed when, items answered, takes. No values |
| `GET /api/me/insights` | the insights engine on the gathered profile: title, group, text, actions, timing, symbols, unlock counts. No strength, rank, fidelity, inputs or basis |
| `GET /api/me/writeup[?format=md\|html]` | the write-up (`modules/writeup`) as JSON blocks, Markdown or HTML |
| `GET /api/me/export` | everything: the profile snapshot (schema-valid) and the loose one, the full insights result, the write-up, birth data and every answer |

`?as_of=YYYY-MM-DD` reads the profile as of that date. Outputs read the profile through the Yesod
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
- `test_e2e.py`: over a real socket: dev login → birth data (static geocoder, Jyotish stub) →
  the full QCAE → profile → insights → write-up (JSON, Markdown, HTML) → export.
- `test_pipeline.py`: all nine exams scored into the store, ask-once, divergence follow-up and
  explanation, the self-harm items, answer checks, retakes, account isolation.

## 9. Assumed here (proposed)

- Routes, payloads and the session flow above; observation ids `<module>-<session>`.
- The Borderline composite is re-scored after any session once a profile has one.
- `subject.birth.*` key names (`date`, `time`, `place`, `lat`, `lon`, `tz`,
  `time_uncertainty_min`, and `geonameid`, `utc`, `utc_offset`, `offset_source`, `time_check`).
  The registry admits them through `subject.*`. The pipeline's birth take carries the first
  group; the server adds the second (and the IANA `tz`) as key observations after it.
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
