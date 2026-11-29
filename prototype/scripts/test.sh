#!/usr/bin/env bash
# Запускает автотесты ВС_Тесты в клиенте и печатает результат. Код 1, если есть FAIL.
set -u
source "$(dirname "$0")/env.sh"
OUT="$LOG_DIR/test-result.txt"
rm -f "$OUT"
V8_TIMEOUT="${V8_TIMEOUT:-600}" v8run ENTERPRISE "$LOG_DIR/test.log" /C"ВС_ЗапуститьТесты;$OUT"
if [ ! -s "$OUT" ]; then
  echo "test: нет файла результата ($TARGET)" >&2; cat "$LOG_DIR/test.log" >&2; exit 2
fi
sed -i '1s/^\xEF\xBB\xBF//' "$OUT"
cat "$OUT"
grep -q "^FAIL" "$OUT" && exit 1
exit 0
