#!/usr/bin/env bash
# Синтаксический контроль модулей расширения (Конфигуратор, пакетный режим).
set -u
source "$(dirname "$0")/env.sh"
LOG="$LOG_DIR/check.log"
v8run DESIGNER "$LOG" /CheckModules -ThinClient -WebClient -Server -Extension "$EXT_NAME"
rc=$?
if [ $rc -ne 0 ] || ! grep -qiE "No syntax errors|ошибок не обнаружено" "$LOG"; then
  cat "$LOG" >&2; echo "check: FAIL ($TARGET)" >&2; exit 1
fi
echo "check: OK ($TARGET)"
