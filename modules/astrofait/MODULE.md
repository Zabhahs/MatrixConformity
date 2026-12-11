# modules/astrofait

The ephemeris engine: the Astrolog 7.80 source tree (AstroFAIT), with the Swiss Ephemeris sources
and the `.se1` ephemeris files. It is one of the project's own system modules, maintained and tuned
here like any other. It originated as github.com/zabhahs/astrofait at commit
`b28a3ab9fbac34fd68c851e61da79cf430d92f58`. Nothing in the project fetches it from outside.

Used by:

- `modules/jyotish/build.sh`: compiles the ephemeris driver from `swe*.cpp` / `swe*.h`.
- `modules/jyotish/jyotish.py`: reads the `.se1` files from here by default (`--ephe`).
- `modules/babylonian/build.sh`: compiles the Babylonian driver (`drv_bab`) from the same `swe*.cpp` /
  `swe*.h` plus `swehel.cpp`, and copies `sefstars.txt` beside it with one star added;
  `python -m babylonian` reads the `.se1` files from here by default.
- `modules/visualizer/astrofait/render.sh`: builds headless Astrolog for the armillary render.
- `.devcontainer/post-create.sh`, `server/run.sh`, CI.

`swehel.cpp` (heliacal events: `swe_heliacal_ut`, `swe_vis_limit_mag`) was added in 2026 from upstream
`swehel.c` at tag `v2.10.03` of github.com/aloistr/swisseph, the same Swiss Ephemeris version
(`SE_VERSION` 2.10.03) and dual AGPL / Swiss Ephemeris Professional licence as the other SE sources
here, with its header intact. It is vendored like them: CRLF line ends, the code wrapped in
`#include "astrolog.h"` / `#ifdef SWISS` … `#endif` with a closing `/* swehel.cpp */` line,
nothing else changed. Only the Babylonian driver
compiles it (with the stub `astrolog.h` of `modules/jyotish/stub`); Astrolog's own `Makefile` does
not list it, and it does not compile against Astrolog's `astrolog.h` (its local names, e.g. `R`,
collide with Astrolog's macros).

After changing the Swiss Ephemeris sources, rebuild the drivers with `modules/jyotish/build.sh` and
`modules/babylonian/build.sh` and run `python3 -m unittest discover -s jyotish/tests -t .` and
`python3 -m unittest discover -s babylonian/tests -t .` from `modules/`.
