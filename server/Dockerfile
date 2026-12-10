# The whole app in one process: the exam runner API, the prototype UI (live mode) and the soul renderer.
# Build from the repository root:   docker build -f server/Dockerfile -t matrixconformity .
# Run:   docker run -p 8750:8750 -v mc-data:/data -e MC_PUBLIC_URL=https://your.host \
#          -e MC_OWNER_PASS_HASH='pbkdf2_sha256$...' matrixconformity
# Storage: SQLite files under /data (mount a persistent volume there). docs/modules/server.md, Deployment.
FROM python:3.12-slim

ARG GEONAMES=1
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    MC_HOST=0.0.0.0 MC_PORT=8750 MC_DATA_DIR=/data MC_GEONAMES_DB=/app/geonames/geonames.sqlite \
    MC_GEONAMES_BUILD=0 MC_LOG_LEVEL=INFO

WORKDIR /app
COPY server/requirements.txt server/requirements.txt
RUN pip install --no-cache-dir -r server/requirements.txt

# The modules read their maps, rules and rulings from modules/ and docs/ at run time.
COPY modules modules
COPY docs docs
COPY knowledgebase knowledgebase
COPY ui ui
COPY server server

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
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8750/healthz', timeout=4)"
CMD ["python", "-m", "examrunner", "serve"]
