# Exam runner backend (server/)

An HTTP API that the UI prototype (`ui/prototype`) can drive: sign-in, birth data, exams with
ask-once and split responses, scoring into the Universal Profile, and the outputs (insights,
write-up, JSON export). Status: proposed.

```sh
cd server
pip install -r requirements.txt
MC_DEV_LOGIN=1 MC_GEOCODER=static MC_STATIC_PLACES=tests/fixtures/places.json MC_TIMEZONE=static \
  python3 -m examrunner serve                       # http://127.0.0.1:8750
python3 -m unittest discover -s tests -t . -v       # what CI runs
```

## 1. Stack, and why

Standard library `http.server` (`ThreadingHTTPServer`) and `sqlite3`, plus four pinned packages
(`requirements.txt`): **PyJWT** and **cryptography** for ID token signatures and the Apple client
secret, **jsonschema** (the profile store validates its exports), **timezonefinder** for an
offline IANA zone lookup.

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
| `MC_GEOCODER` | `nominatim` | `nominatim`, `google` or `static` |
| `NOMINATIM_URL`, `NOMINATIM_USER_AGENT` | `https://nominatim.openstreetmap.org`, none | the Nominatim instance and the identifying User-Agent its usage policy asks for (required) |
| `GOOGLE_MAPS_API_KEY` | | Google Geocoding and Time Zone APIs |
| `MC_TIMEZONE` | `timezonefinder` | `timezonefinder` (offline), `google` or `static` |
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

`GET /api/geocode?q=` → candidates `{name, lat, lon, country_code}`. `PUT /api/me/birth {date,
time | null, time_uncertainty_min?, place: {query} | {name, lat, lon}}` geocodes (first hit for a
query), looks up the IANA zone, stores the record, appends a `subject.birth.*` observation
(Keter) and, when the birth time is known and the driver is configured, runs the Jyotish engine
and ingests its output (`--kind jyotish`, with the birth-time uncertainty).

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

Not scored: `pasqbs` and `pasqc` (no scorer reads them yet); their answers stay in the runner's
store and the export.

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
- `test_e2e.py`: over a real socket: dev login → birth data (static geocoder, Jyotish stub) →
  the full QCAE → profile → insights → write-up (JSON, Markdown, HTML) → export.
- `test_pipeline.py`: all nine exams scored into the store, ask-once, divergence follow-up and
  explanation, the self-harm items, answer checks, retakes, account isolation.

## 9. Assumed here (proposed)

- Routes, payloads and the session flow above; observation ids `<module>-<session>`.
- The Borderline composite is re-scored after any session once a profile has one.
- `subject.birth.*` key names (`date`, `time`, `place`, `lat`, `lon`, `tz`,
  `time_uncertainty_min`).
- The geocoder's first hit is used for a bare query; the UI should offer the candidates instead.
- Scale-level divergence prompts: below a third of the range "toward the low end", above two
  thirds "toward the high end", else "in the middle".

## 10. Decisions for the owner

1. The observer polarity form (`anima_animus.polarity_observer`) is not offered: it needs a way
   to invite an observer (a link with its own token). Build it?
2. `pasqbs` and `pasqc` are administered but have no scorer.
3. Default geocoder: Nominatim (free, needs a User-Agent, one request per second on the public
   instance) or Google (key, paid).
