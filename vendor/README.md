# vendor/

## astrofait/

The Astrolog 7.80 source tree (AstroFAIT) with the Swiss Ephemeris sources and `.se1` ephemeris
files. It was copied in from github.com/zabhahs/astrofait at commit
`b28a3ab9fbac34fd68c851e61da79cf430d92f58` and is maintained in this repository from now on: edit and
tune it here. Nothing in the project fetches it from outside.

Used by:

- `modules/jyotish/build.sh`: compiles the ephemeris driver from `swe*.cpp` / `swe*.h`.
- `modules/jyotish/jyotish.py`: reads the `.se1` files from here by default (`--ephe`).
- `modules/visualizer/astrofait/render.sh`: builds headless Astrolog for the armillary render.
- `.devcontainer/post-create.sh`, `server/run.sh`, CI.
