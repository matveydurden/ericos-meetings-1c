#!/usr/bin/env bash
# Собирает файл расширения dist/ВнутренниеСовещания.cfe из базы (после load.sh).
set -u
source "$(dirname "$0")/env.sh"
mkdir -p "$REPO_DIR/dist"
OUT="$REPO_DIR/dist/$EXT_NAME.cfe"
rm -f "$OUT"
ib config save --extension="$EXT_NAME" "$OUT" > "$LOG_DIR/build.log" 2>&1
if [ ! -s "$OUT" ]; then cat "$LOG_DIR/build.log" >&2; echo "build: FAIL" >&2; exit 1; fi
echo "build: OK $OUT ($(stat -c %s "$OUT") байт)"
