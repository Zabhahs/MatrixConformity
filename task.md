# Tasks: real-time sky and armillary landmark

- [x] A. Renderer: real Sun position, day/golden/night blend, armillary mesh from sphere data, fog cap and height-graded haze, night halo in the fog, bloom, motes, ground texture, regionAt, observer/clock/fit options
- [x] B. Resolver/server/AstroFAIT: per-chart sphere on the server (built, cached), `scene.armillary`, `scene.sky.observer`, `style.time_of_day`, `style.armillary`, schema, scenes, tests, docs
- [x] C. App: Soul view and hero on the WebGL renderer, observer from device (no prompt), regionAt taps, 2D fallback in the same palette
- [x] Integration: armillary keys in map and schema, gzip on server responses, scenes re-resolved, day/golden/night screenshots, resolver 32 OK, server 85 OK (1 skipped)
- [ ] Retake `desktop-01-welcome.png` / `phone-01-welcome.png` (hero now runs the renderer)
- [ ] Docker image build (not verifiable here)
