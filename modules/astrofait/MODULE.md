# modules/astrofait

The ephemeris engine: the Astrolog 7.80 source tree (AstroFAIT), with the Swiss Ephemeris sources
and the `.se1` ephemeris files. It is one of the project's own system modules, maintained and tuned
here like any other. It originated as github.com/zabhahs/astrofait at commit
`b28a3ab9fbac34fd68c851e61da79cf430d92f58`. Nothing in the project fetches it from outside.

Used by:

- `modules/jyotish/build.sh`: compiles the ephemeris driver from `swe*.cpp` / `swe*.h`.
- `modules/jyotish/jyotish.py`: reads the `.se1` files from here by default (`--ephe`).
- `modules/babylonian/build.sh`: compiles the Babylonian driver (`drv_bab`) from the same `swe*.cpp` /
  `swe*.h`, and copies `sefstars.txt` beside it with one star added; `python -m babylonian` reads the
  `.se1` files from here by default.
- `modules/visualizer/astrofait/render.sh`: builds headless Astrolog for the armillary render.
- `.devcontainer/post-create.sh`, `server/run.sh`, CI.

After changing the Swiss Ephemeris sources, rebuild the driver with `modules/jyotish/build.sh` and run
`python3 -m unittest discover -s jyotish/tests -t .` from `modules/`.
