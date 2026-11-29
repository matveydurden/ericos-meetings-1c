#!/usr/bin/env bash
# Генерирует XML метаданных и загружает расширение из src/ext в базу.
set -u
source "$(dirname "$0")/env.sh"
python3 "$REPO_DIR/tools/gen_ext.py" "$EXT_SRC" > /dev/null || exit 1
LOG="$LOG_DIR/load.log"
{
  if ! ib extension list 2>&1 | grep -q "name *: *$EXT_NAME\|\"$EXT_NAME\"\|^$EXT_NAME"; then
    ib extension create --name="$EXT_NAME" --name-prefix=ВС_ 2>&1
  fi
  ib config import --extension="$EXT_NAME" "$EXT_SRC" 2>&1
  ib config apply --extension="$EXT_NAME" --force 2>&1
} > "$LOG"
if grep -qE "\[ERROR\]|error|ошибк" "$LOG"; then
  grep -E "ERROR|error|ошибк" "$LOG" >&2
  echo "load: FAIL ($TARGET)" >&2; exit 1
fi
echo "load: OK ($TARGET)"
