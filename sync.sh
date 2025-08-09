rsync -avz --delete \
  --exclude '.yml' \
  --exclude '.git/' \
  --exclude '.venv/' \
  --exclude '.vscode/' \
  --exclude 'outputs/' \
  --exclude 'backup/' \
  --exclude 'logs/' \
  --exclude 'doc/' \
  /Users/de/dewww/dnexts/py-dnexts-price \
  lqx@ma01:/home/lqx/dev/dnexts