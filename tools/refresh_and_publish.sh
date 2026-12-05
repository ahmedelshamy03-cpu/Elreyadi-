#!/usr/bin/env bash
# الرياضي - refresh the feed and republish to https://elreyadi.surge.sh
# Usage, from the bundle root:  bash tools/refresh_and_publish.sh [--dry-run]
set -u
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DOMAIN="${SURGE_DOMAIN:-elreyadi.surge.sh}"
BUILD="${BUILD_DIR:-$SRC/site}"
DRY=""
[ "${1:-}" = "--dry-run" ] && DRY=1

if [ -f "$SRC/surge-token.txt" ]; then
  export SURGE_LOGIN="${SURGE_LOGIN:-ahmed.elshamy03@gmail.com}"
  export SURGE_TOKEN="${SURGE_TOKEN:-$(cat "$SRC/surge-token.txt")}"
fi

cd "$SRC" || exit 1

echo "[1/3] news feed"
NEWS_OUT=$(python3 tools/update_feeds.py 2>&1)
echo "$NEWS_OUT" | tail -3

echo "[2/3] fixtures"
FIX_OUT=$(python3 tools/update_fixtures.py 2>&1)
echo "$FIX_OUT" | tail -2

if ! printf '%s\n%s\n' "$NEWS_OUT" "$FIX_OUT" | grep -q 'RESULT=updated'; then
  echo "RESULT=nochange - nothing new, skipped the rebuild and the upload"
  exit 0
fi

echo "[3/3] stage and publish"
mkdir -p "$BUILD" || exit 1
cp index.html style.css app.js sw.js manifest.webmanifest data.json fixtures.json "$BUILD"/ || exit 1
rm -rf "$BUILD/archive" && cp -r archive "$BUILD/archive" || exit 1

if [ -n "$DRY" ]; then
  echo "RESULT=updated - dry run: staged into $BUILD but not uploaded"
  exit 0
fi

npx --yes surge "$BUILD" "$DOMAIN" 2>&1 | tail -3
