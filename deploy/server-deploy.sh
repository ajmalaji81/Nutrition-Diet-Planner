#!/usr/bin/env bash
# Runs on the VPS when GitHub Actions connects with the restricted deploy key.
# Install once:  cp ~/Nutrition-Diet-Planner/deploy/server-deploy.sh /root/deploy-nutrition.sh && chmod 700 /root/deploy-nutrition.sh
set -euo pipefail
APP_DIR=/root/Nutrition-Diet-Planner
cd "$APP_DIR"

echo "Previous version: $(git rev-parse --short HEAD)"
docker exec nutrition-diet-planner cp /data/db.sqlite3 /data/db-pre-deploy.sqlite3 || echo "(no backup made)"

git fetch --quiet origin main
git reset --hard origin/main   # .env is untracked, so it is kept
echo "New version: $(git rev-parse --short HEAD)"

docker compose up -d --build

for i in $(seq 1 24); do
  status=$(docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}' nutrition-diet-planner)
  [ "$status" = healthy ] && { echo "Deployed. Container is healthy."; exit 0; }
  sleep 5
done
echo "Container did not become healthy:"; docker logs nutrition-diet-planner --tail 25
exit 1
