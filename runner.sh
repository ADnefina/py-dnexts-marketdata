#!/bin/sh
set -e

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
if [ -f "/app/src/main_price.py" ]; then
  APP_DIR="/app"
else
  APP_DIR="$SCRIPT_DIR"
fi

PYTHON_BIN=${PYTHON_BIN:-python}
INTERVAL=${INTERVAL:-10}
LOG_DIR=${LOG_DIR:-"$APP_DIR/logs"}

mkdir -p "$LOG_DIR"

current_log_file() {
  printf '%s/app_%s.log\n' "$LOG_DIR" "$(date +%F)"
}

while true; do
  log_file=$(current_log_file)
  {
    echo "=== Running job at $(date '+%F %T %z') ==="
    if "$PYTHON_BIN" "$APP_DIR/src/main_price.py"; then
      status=0
    else
      status=$?
      echo "=== Job failed with exit code $status ==="
    fi
    echo "=== Job finished, sleeping $INTERVAL sec ==="
  } >> "$log_file" 2>&1
  sleep "$INTERVAL"
done
