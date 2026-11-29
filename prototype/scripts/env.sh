#!/usr/bin/env bash
# Единственное место с путями. Всё можно переопределить переменными окружения.
#   TARGET=stub (по умолчанию) — крошечная база-заглушка, тесты за секунды;
#   TARGET=unf                 — настоящая демо-база УНФ.
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
V8_VER="${V8_VER:-8.5.1.1522}"
V8_DIR="${V8_DIR:-/opt/1cv8/x86_64/$V8_VER}"
V8_BIN="$V8_DIR/1cv8"
IBCMD="$V8_DIR/ibcmd"
TARGET="${TARGET:-stub}"
if [ "$TARGET" = "unf" ]; then
  IB_PATH="${IB_PATH:-$HOME/ib/unf}"
  IB_USER="${IB_USER-Администратор}"
else
  IB_PATH="${IB_PATH:-$HOME/ib/stub}"
  IB_USER="${IB_USER-}"
fi
IB_PASS="${IB_PASS:-}"
IB_DATA="${IB_DATA:-$IB_PATH-data}"     # рабочий каталог ibcmd (свой у каждой базы)
EXT_NAME="${EXT_NAME:-ВнутренниеСовещания}"
EXT_SRC="$REPO_DIR/src/ext"
LOG_DIR="${LOG_DIR:-/tmp/meetings-unf-logs}"
COMPAT_MODE="Version8_5_1"   # из .ref/unf/Configuration.xml
mkdir -p "$LOG_DIR" "$IB_DATA"

# ibcmd по файловой базе
ib() { "$IBCMD" "$@" --data="$IB_DATA" --db-path="$IB_PATH"; }

# Аргументы авторизации для 1cv8
auth_args() {
  [ -n "$IB_USER" ] && printf '%s\n' "/N$IB_USER"
  [ -n "$IB_PASS" ] && printf '%s\n' "/P$IB_PASS"
  return 0
}

# Пакетный запуск 1cv8 под виртуальным дисплеем: v8run <РЕЖИМ> <лог> <аргументы...>
v8run() {
  local mode="$1" log="$2"; shift 2
  : > "$log"
  local auth=(); mapfile -t auth < <(auth_args)
  timeout "${V8_TIMEOUT:-900}" xvfb-run -a "$V8_BIN" "$mode" /F "$IB_PATH" "${auth[@]}" \
    /DisableStartupDialogs /DisableStartupMessages /Out "$log" "$@"
  local rc=$?
  sed -i '1s/^\xEF\xBB\xBF//' "$log"
  return $rc
}
