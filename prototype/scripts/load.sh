#!/usr/bin/env bash
# Генерирует XML метаданных и загружает расширение из src/ext в базу.
#   stub: ibcmd (секунды); unf: пакетный Конфигуратор (ibcmd в УНФ часами строит индекс справки).
set -u
source "$(dirname "$0")/env.sh"
python3 "$REPO_DIR/tools/gen_ext.py" "$EXT_SRC" > /dev/null || exit 1
LOG="$LOG_DIR/load.log"
fail() { cat "$LOG" >&2; echo "load: FAIL ($TARGET)" >&2; exit 1; }
if [ "$TARGET" = "unf" ]; then
  v8run DESIGNER "$LOG" /LoadConfigFromFiles "$EXT_SRC" -Extension "$EXT_NAME" || fail
  v8run DESIGNER "$LOG" /UpdateDBCfg -Extension "$EXT_NAME" || fail
  grep -qiE "ошибк|error" "$LOG" && fail
else
  {
    if ! ib extension list 2>&1 | grep -q "\"$EXT_NAME\""; then
      ib extension create --name="$EXT_NAME" --name-prefix=ВС_ 2>&1
    fi
    ib config import --extension="$EXT_NAME" "$EXT_SRC" 2>&1
    ib config apply --extension="$EXT_NAME" --force 2>&1
  } > "$LOG"
  grep -qE "\[ERROR\]|error|ошибк" "$LOG" && fail
fi
echo "load: OK ($TARGET)"
