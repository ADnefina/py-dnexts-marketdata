#!/bin/bash

HOST="jp01"


rsync -avz --delete \
  --exclude '.yml' \
  --exclude '.git/' \
  --exclude '.venv/' \
  --exclude '.vscode/' \
  --exclude 'outputs/' \
  --exclude 'backup/' \
  --exclude 'logs/' \
  --exclude 'doc/' \
  --exclude '**/__pycache__/' \
  /Users/de/dewww/dnexts/py-dnexts-price \
  "lqx@$HOST:/home/lqx/dev/dnexts"

echo ""
echo "✅ Files have been synced to $HOST server."
echo ""