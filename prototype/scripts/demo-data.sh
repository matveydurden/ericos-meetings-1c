#!/usr/bin/env bash
# Заполняет базу демо-данными (то же, что кнопка в обработке «Заполнение тестовыми данными»).
set -u
source "$(dirname "$0")/env.sh"
OUT="$LOG_DIR/demo-data.txt"
rm -f "$OUT"
V8_TIMEOUT="${V8_TIMEOUT:-600}" v8run ENTERPRISE "$LOG_DIR/demo.log" /C"ВС_ЗаполнитьДемо;$OUT"
[ -s "$OUT" ] || { echo "demo-data: нет результата" >&2; cat "$LOG_DIR/demo.log" >&2; exit 1; }
sed -i '1s/^\xEF\xBB\xBF//' "$OUT"; cat "$OUT"
