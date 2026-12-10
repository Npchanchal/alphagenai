#!/usr/bin/env bash
# Publish sites/ocotilloinnovation.com to Hostinger shared hosting over SSH.
# First run moves the existing WordPress out of public_html into a dated folder
# in the account home (not web-reachable). Later runs only replace the static files.
#
#   HOSTINGER_SSH_HOST=… HOSTINGER_SSH_USER=u123456789 scripts/deploy-ocotillo-site.sh
set -euo pipefail

HOST="${HOSTINGER_SSH_HOST:?set HOSTINGER_SSH_HOST (hPanel → Advanced → SSH Access)}"
USER_NAME="${HOSTINGER_SSH_USER:?set HOSTINGER_SSH_USER (e.g. u123456789)}"
PORT="${HOSTINGER_SSH_PORT:-65002}"
KEY="${HOSTINGER_SSH_KEY:-$HOME/.ssh/ocotillo_hostinger}"
DOMAIN="ocotilloinnovation.com"
REMOTE_DIR="domains/$DOMAIN"
SITE_DIR="$(cd "$(dirname "$0")/../sites/$DOMAIN" && pwd)"
STAMP="$(date +%Y-%m-%d)"

ssh_run() {
  ssh -i "$KEY" -p "$PORT" -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new \
    "$USER_NAME@$HOST" "$@"
}

echo "== Checking $REMOTE_DIR/public_html on $HOST"
ssh_run "test -d $REMOTE_DIR/public_html" || { echo "FAIL: ~/$REMOTE_DIR/public_html not found"; exit 1; }

if ssh_run "test -f $REMOTE_DIR/public_html/wp-config.php"; then
  # Hostinger marks domains/<domain>/ DO_NOT_UPLOAD_HERE; keep the backup in ~.
  BACKUP="\$HOME/ocotillo_site_backup_$STAMP"
  echo "== WordPress found; moving public_html contents to ~/ocotillo_site_backup_$STAMP"
  ssh_run "set -e; test ! -e $BACKUP; mkdir -p $BACKUP; cd $REMOTE_DIR/public_html; \
    find . -mindepth 1 -maxdepth 1 -exec mv -t $BACKUP/ {} +; echo moved \$(ls -A $BACKUP | wc -l) entries"
fi

echo "== Uploading static site"
COPYFILE_DISABLE=1 tar -C "$SITE_DIR" --no-xattrs --exclude .DS_Store -czf - . \
  | ssh_run "set -e; cd $REMOTE_DIR/public_html; rm -rf assets; tar -xzf -; \
      find . -type d -exec chmod 755 {} +; find . -type f -exec chmod 644 {} +; ls -la"

echo "== Verifying https://$DOMAIN"
code="$(curl -s -o /dev/null -w '%{http_code}' "https://$DOMAIN/")"
body="$(curl -s "https://$DOMAIN/")"
if [[ "$code" == "200" && "$body" == *"Two brands, one accountable company"* ]]; then
  echo "OK: https://$DOMAIN serves the company page"
else
  echo "WARN: HTTP $code; page marker not found yet (LiteSpeed/CDN cache may need a purge in hPanel)"
fi
