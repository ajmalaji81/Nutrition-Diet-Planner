#!/usr/bin/env bash
# Deploys NutriPlan on an Ubuntu/Debian VPS (nginx + gunicorn + systemd, SQLite).
# Usage (as root):  bash setup.sh [domain]
# Re-running updates the code and restarts the app.
set -euo pipefail

DOMAIN="${1:-}"
APP_USER=nutriplan
APP_DIR=/opt/nutriplan
REPO=https://github.com/ajmalaji81/Nutrition-Diet-Planner.git
ENV_FILE=/etc/nutriplan.env
SERVER_IP="${SERVER_IP:-$(hostname -I | awk '{print $1}')}"

[ "$(id -u)" -eq 0 ] || { echo "Run as root."; exit 1; }

# Refuse to clash with another web server already on port 80.
if ss -ltnp 2>/dev/null | grep -E ':80\s' | grep -qv nginx; then
  echo "Something other than nginx is already listening on port 80:"
  ss -ltnp | grep -E ':80\s'
  echo "Stop it or tell me what it is before continuing. Nothing was changed."
  exit 1
fi

apt-get update -y
apt-get install -y python3 python3-venv python3-pip nginx git

id -u "$APP_USER" >/dev/null 2>&1 || useradd --system --create-home --shell /usr/sbin/nologin "$APP_USER"

if [ -d "$APP_DIR/.git" ]; then
  git -C "$APP_DIR" pull --ff-only
else
  git clone "$REPO" "$APP_DIR"
fi
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

sudo -u "$APP_USER" python3 -m venv "$APP_DIR/.venv"
sudo -u "$APP_USER" "$APP_DIR/.venv/bin/pip" install -q -r "$APP_DIR/requirements.txt"

# Environment file (secret key generated once and kept on re-runs).
if [ ! -f "$ENV_FILE" ]; then
  SECRET=$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')
  echo "DJANGO_SECRET_KEY=$SECRET" > "$ENV_FILE"
fi
HOSTS="$SERVER_IP,localhost"; ORIGINS="http://$SERVER_IP"
if [ -n "$DOMAIN" ]; then HOSTS="$HOSTS,$DOMAIN,www.$DOMAIN"; ORIGINS="$ORIGINS,http://$DOMAIN,https://$DOMAIN,https://www.$DOMAIN"; fi
grep -v -E '^(DJANGO_DEBUG|DJANGO_ALLOWED_HOSTS|DJANGO_CSRF_TRUSTED_ORIGINS)=' "$ENV_FILE" > "$ENV_FILE.tmp" || true
{ cat "$ENV_FILE.tmp"; echo "DJANGO_DEBUG=0"; echo "DJANGO_ALLOWED_HOSTS=$HOSTS"; echo "DJANGO_CSRF_TRUSTED_ORIGINS=$ORIGINS"; } > "$ENV_FILE"
rm -f "$ENV_FILE.tmp"
chmod 640 "$ENV_FILE"; chown root:"$APP_USER" "$ENV_FILE"

cd "$APP_DIR"
run() { sudo -u "$APP_USER" env $(grep -v '^#' "$ENV_FILE" | xargs) "$APP_DIR/.venv/bin/python" manage.py "$@"; }
run migrate --no-input
run collectstatic --no-input

install -m 644 "$APP_DIR/deploy/nutriplan.service" /etc/systemd/system/nutriplan.service
sed "s/__SERVER_NAMES__/${DOMAIN:+$DOMAIN www.$DOMAIN }$SERVER_IP _/" "$APP_DIR/deploy/nginx.conf" > /etc/nginx/sites-available/nutriplan
ln -sf /etc/nginx/sites-available/nutriplan /etc/nginx/sites-enabled/nutriplan
rm -f /etc/nginx/sites-enabled/default
nginx -t

systemctl daemon-reload
systemctl enable --now nutriplan
systemctl restart nutriplan
systemctl reload nginx

echo
echo "Done. Open: http://$SERVER_IP"
if [ -n "$DOMAIN" ]; then
  echo "For HTTPS (needed to install as a phone app) point the domain's A record at $SERVER_IP, then run:"
  echo "  apt-get install -y certbot python3-certbot-nginx && certbot --nginx -d $DOMAIN -d www.$DOMAIN"
  echo "  then add DJANGO_HTTPS=1 to $ENV_FILE and run: systemctl restart nutriplan"
fi
