#!/bin/bash

HOST="jp01"

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

rsync -avz --delete \
  --exclude '.yml' \
  --exclude '.yml-docker' \
  --exclude '.git/' \
  --exclude '.venv/' \
  --exclude '.vscode/' \
  --exclude 'outputs/' \
  --exclude 'backup/' \
  --exclude 'logs/' \
  --exclude 'doc/' \
  --exclude '**/__pycache__/' \
  "$SCRIPT_DIR" \
  "lqx@$HOST:/home/lqx/dev/dnexts"

echo ""
echo "✅ Files have been synced to $HOST server."
echo ""