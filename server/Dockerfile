# The whole app in one process: the exam runner API, the prototype UI (live mode) and the soul renderer.
# Build from the repository root:   docker build -f server/Dockerfile -t matrixconformity .
# Run:   docker run -p 8750:8750 -v mc-data:/data -e MC_PUBLIC_URL=https://your.host \
#          -e MC_OWNER_PASS_HASH='pbkdf2_sha256$...' matrixconformity
# Storage: SQLite files under /data (mount a persistent volume there), or MC_DB and MC_PROFILE_DB set to a
# postgresql:// URL (psycopg is installed). The port is MC_PORT, else PORT (container hosts set it), else 8750.
# docs/modules/server.md, Deployment; docs/DEPLOY.md (the hosted proof of concept).

# The chart engines, compiled from the Swiss Ephemeris sources in AstroFAIT (modules/astrofait) in their own
# stage, so the runtime image carries the programs and not the compiler: the Jyotish driver, the Babylonian
# driver (with its star file) and the headless Astrolog for each subject's chart sphere (scene.armillary).
# Each is run once on the real ephemeris here, as .devcontainer/post-create.sh does. The full python image
# carries g++ and make (and the same Debian release as the slim runtime image), so no packages are installed.
FROM python:3.12 AS engines
COPY server/requirements.txt /src/server/requirements.txt
RUN pip install --no-cache-dir -r /src/server/requirements.txt
COPY modules /src/modules
RUN bash /src/modules/jyotish/build.sh /src/modules/astrofait \
 && cd /src/modules/jyotish && python jyotish.py --ephe /src/modules/astrofait --drv build/drv --name smoke \
      --local "1990-01-01 12:00" --tz America/Los_Angeles --lat 47.6 --lon -122.3 --asof 2026-12-10 > /dev/null
RUN bash /src/modules/babylonian/build.sh /src/modules/astrofait \
 && cd /src/modules && python -m babylonian chart --date 1990-01-01 --ephe /src/modules/astrofait --name smoke > /dev/null
RUN bash /src/modules/visualizer/astrofait/build.sh /src/modules/astrofait /opt/astrolog \
 && cd /src/modules/astrofait && /opt/astrolog/astrolog -qb 1 1 1990 20:00 0 0 122.3W 47.6N -s Lahiri -c 14 > /dev/null

FROM python:3.12-slim

ARG GEONAMES=1
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    MC_HOST=0.0.0.0 MC_DATA_DIR=/data MC_GEONAMES_DB=/app/geonames/geonames.sqlite \
    MC_GEONAMES_BUILD=0 MC_LOG_LEVEL=INFO \
    MC_ASTROLOG=/app/bin/astrolog MC_ASTROLOG_EPHE=/app/modules/astrofait \
    MC_JYOTISH_DRV=/app/modules/jyotish/build/drv MC_JYOTISH_EPHE=/app/modules/astrofait \
    MC_BABYLONIAN_DRV=/app/modules/babylonian/build/drv_bab MC_BABYLONIAN_EPHE=/app/modules/astrofait

WORKDIR /app
COPY server/requirements.txt server/requirements-pg.txt server/
RUN pip install --no-cache-dir -r server/requirements-pg.txt

# The modules read their maps, rules and rulings from modules/ and docs/ at run time.
COPY modules modules
COPY docs docs
COPY knowledgebase knowledgebase
COPY ui ui
COPY server server
COPY --from=engines /opt/astrolog/astrolog /app/bin/astrolog
COPY --from=engines /src/modules/jyotish/build/drv /app/modules/jyotish/build/drv
# the Babylonian driver reads the star file beside it
COPY --from=engines /src/modules/babylonian/build/drv_bab /src/modules/babylonian/build/sefstars.txt /app/modules/babylonian/build/

WORKDIR /app/server
# The GeoNames place database (cities1000, about 165,000 places) is built into the image, so a
# start needs no network. GEONAMES=0 skips it (then set MC_GEONAMES_BUILD=1 or mount a database).
RUN mkdir -p /app/geonames /data && if [ "$GEONAMES" = "1" ]; then \
      python -m examrunner.geonames_import build --db /app/geonames/geonames.sqlite; fi \
 && useradd --system --uid 10001 mc && chown -R mc /data /app/geonames
USER mc
VOLUME /data
EXPOSE 8750
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import os, urllib.request; p = os.environ.get('MC_PORT') or os.environ.get('PORT') or '8750'; urllib.request.urlopen('http://127.0.0.1:%s/healthz' % p, timeout=4)"
CMD ["python", "-m", "examrunner", "serve"]
