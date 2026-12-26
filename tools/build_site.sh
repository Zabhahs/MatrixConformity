#!/usr/bin/env bash
# Assembles the static site: the page (ui/prototype, live edition live.html) and the soul renderer
# (modules/visualizer/renderer and its shaders), at the same repository-relative paths, so the page finds
# the renderer at ../../modules/visualizer/renderer/. Used by Vercel (vercel.json buildCommand), by the
# GitHub Pages workflow and by the local Vercel stand-in (tools/vercel_standin.py).
#   bash tools/build_site.sh [OUT]      (default OUT: _site)
# Only bash, mkdir, cp, rm and find: it runs in Vercel's build image as it is. docs/, server/ and
# knowledgebase/ are never copied.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-_site}"
case "$OUT" in /*) ;; *) OUT="$REPO/$OUT" ;; esac
rm -rf "$OUT"
mkdir -p "$OUT/ui" "$OUT/modules/visualizer"
cp -r "$REPO/ui/prototype" "$OUT/ui/prototype"
rm -rf "$OUT/ui/prototype/screens" "$OUT/ui/prototype/build_data.py"
cp -r "$REPO/modules/visualizer/renderer" "$OUT/modules/visualizer/renderer"
rm -rf "$OUT/modules/visualizer/renderer/screens" "$OUT/modules/visualizer/renderer/headless_check.cjs"
cp -r "$REPO/modules/visualizer/shaders" "$OUT/modules/visualizer/shaders"
find "$OUT" -name __pycache__ -type d -prune -exec rm -rf {} +
cat > "$OUT/index.html" <<'EOF'
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>MatrixConformity</title>
<style>body{background:#07060c;color:#d8d4c8;font:16px/1.6 Georgia,serif;max-width:36em;margin:4em auto;padding:0 1em}a{color:#e0c36c}</style>
</head><body>
<h1>MatrixConformity</h1>
<ul>
<li><a href="ui/prototype/index.html">UI prototype</a></li>
<li><a href="modules/visualizer/renderer/index.html">Soul renderer demo</a></li>
</ul>
</body></html>
EOF
touch "$OUT/.nojekyll"
echo "site assembled in $OUT ($(find "$OUT" -type f | wc -l) files)"
