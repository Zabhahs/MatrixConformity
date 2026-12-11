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
