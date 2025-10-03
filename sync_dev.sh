#!/bin/bash

USER="next"
HOST="next"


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
  "$USER@$HOST:/Users/next/dev"

echo ""
echo "✅ Files have been synced to $HOST server."
echo ""