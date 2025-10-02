#!/bin/sh
set -e

INTERVAL=${INTERVAL:-10}   # 默认 10 秒

while true; do
  echo "=== Running job at $(date) ==="
  python /app/src/main_price.py
  echo "=== Job finished, sleeping $INTERVAL sec ==="
  sleep $INTERVAL
done
