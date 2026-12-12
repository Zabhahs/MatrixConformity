# Babylonian sky backup — checklist (see implementation_plan.md)

- [x] Phase 0 research reports and plan (`docs/research/babylonian-sky/`)
- [x] Phase 1 (heliacal: swehel.cpp, `swe_heliacal_ut`, D2) engine and driver (`modules/babylonian/`, swehel.cpp, stub, tests, CI)
- [x] Phase 2 profile, structure, descent (schema, axes, ingest, export, tree, gather, fidelity, samples)
- [x] Phase 3 server and UI (pipeline, put_birth date-only, tests, live.js)
- [x] Phase 4 visualizer (jy.py, sky, familiar, renderer)
- [x] Phase 5 armillary (sphere.py, armillary.html tradition mode, dw2json.py, render.sh)
- [x] Phase 6 insights and write-up
- [x] Phase 7 docs and TODO

## Tasks: real-time sky and armillary landmark

- [x] A. Renderer: real Sun position, day/golden/night blend, armillary mesh from sphere data, fog cap and height-graded haze, night halo in the fog, bloom, motes, ground texture, regionAt, observer/clock/fit options
- [x] B. Resolver/server/AstroFAIT: per-chart sphere on the server (built, cached), `scene.armillary`, `scene.sky.observer`, `style.time_of_day`, `style.armillary`, schema, scenes, tests, docs
- [x] C. App: Soul view and hero on the WebGL renderer, observer from device (no prompt), regionAt taps, 2D fallback in the same palette
- [x] Integration: armillary keys in map and schema, gzip on server responses, scenes re-resolved, day/golden/night screenshots, resolver 32 OK, server 85 OK (1 skipped)
- [ ] Retake `desktop-01-welcome.png` / `phone-01-welcome.png` (hero now runs the renderer)
- [ ] Docker image build (not verifiable here)

---

# Tasks: daily practice (third plan in `implementation_plan.md`)

Approved by the owner on 2026-12-12 with the recommended decisions P1–P11. The owner's direction
is in `docs/VISION.md`. `[ ]` to do, `[/]` in progress, `[x]` done.

## Build (approved phases)
- [x] Phase 1: answer changes, saving, resume (server) — Sonnet (25 new tests; server suite 139 OK, 3 skipped)
- [x] Phase 2a: Back / Next, outbox, resume, phone shell and test screen (`live.js`, `live.html`, `aero.css`) — Opus (14 headless checks OK)
- [x] Phase 2b: renderer and armillary on phones (`soul.js`, `renderer.js`, `embed.js`, `armillary.html`) — Sonnet
- [x] Phase 2c: the static prototype brought to match (`index.html`, `app.js`), `docs/ui/frutiger-aero.md` — Sonnet (240 page states checked, 0 failures)
- [x] Phase 2c, remainder: the plan's 2c items in the live app (`live.js`, `live.html`, `aero.css`, `soul.js`, `renderer.js`) — Sonnet
- [x] Integration: server suite 139 OK (3 skipped) and browser checks OK; committed and pushed
- [ ] Phases 3–19: revised to the vision, awaiting the owner's approval (`implementation_plan.md`, third plan)

## Vision (owner's second statement)
- [x] The owner's words on file: `docs/VISION.md`
- [x] Chakra mirror marked as to do: `TODO.md` §7
- [x] Architectural requirements: `docs/research/product/architecture.md` — Opus
- [x] Loop council (three Opus councillors, mobile monetization): `docs/audit/loop-council/`
- [x] Council resolution (`docs/audit/loop-council/resolution.md`), and the plan revised from the UX findings, the council and the owner's five statements — Opus

## Instrument gaps (owner's tenth statement)
- [x] AACS: the article's text supplied by the owner and recorded (`docs/research/aacs/`); the six slots serve the TMF in the scorer and were left as they are; proposed wordings for an AACS form in `proposed-form.md`
- [ ] AACS: the owner's choice of A (TMF with attribution), B (an AACS-form block) or C (both) — `TODO.md` §3
- [x] PAI-BOR: 24 items from the owner's codebooks, takeable exam, feature network fed (`docs/research/pai-bor/source.md`)
- [x] SOI-R norm tables reproduced (`modules/soir/norms.json`); the four norm insights run; the cut is proposed
- [ ] The project's own matrix (late stage; `TODO.md` §7)

## Instrument council (owner's eleventh, twelfth and thirteenth statements)

Resolution: `docs/audit/instrument-council/resolution.md`.

- [x] SOI-R norms read as a position with no cut-off: `T.soir_norm` deleted, the four norm rules replaced by SOIR-NORM-POSITION (words only); row from identity, else sex at birth, else both sexes pooled; nearest age group outside a table; z and the row stored on the SOI-R observation (`extra.norm`)
- [x] Demographics asked once: account columns (migration 0004), `PUT /api/me/demographics`, `subject.sex_at_birth` and `subject.gender_identity`, `profile_fill` on the Anima / Animus routing items and the RAADS-R cover items, write-back of in-session answers, "About you" selects in the live UI
- [x] AACS as a new module beside the TMF (`modules/aacs`, exam `aacs`, `aacs.continuum`, insight AACS-SIDE, `docs/modules/aacs.md`); the `aacs` → `tmf_` remap removed; a separate reading from the TMF, both asked
- [x] AACS questions checked against the BPD questions (`modules/aacs/tests/test_non_redundancy.py`); the AACS does not feed the Borderline composite
- [x] Docs and open lists updated (`TODO.md`, `docs/design/open-points.md`, `implementation_plan.md`)
- [x] Code review findings fixed, each with a regression test
