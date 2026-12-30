#!/usr/bin/env bash
# Backs up the SQLite database from the running container to ~/nutrition-backups.
# Run on the server:  bash ~/Nutrition-Diet-Planner/deploy/backup.sh
# Optional daily cron: 0 3 * * * bash /root/Nutrition-Diet-Planner/deploy/backup.sh
set -euo pipefail
C=nutrition-diet-planner
OUT="${BACKUP_DIR:-$HOME/nutrition-backups}"
mkdir -p "$OUT"
docker exec -i "$C" python - <<'PY'
import sqlite3
src = sqlite3.connect('/data/db.sqlite3')
dst = sqlite3.connect('/data/backup.sqlite3')
src.backup(dst)
dst.close()
PY
docker cp "$C:/data/backup.sqlite3" "$OUT/db-$(date +%F).sqlite3"
docker exec "$C" rm -f /data/backup.sqlite3
find "$OUT" -name 'db-*.sqlite3' -mtime +14 -delete
echo "Backup saved to $OUT/db-$(date +%F).sqlite3"
