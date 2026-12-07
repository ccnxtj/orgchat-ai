#!/usr/bin/env bash
# Start OrgChat on http://127.0.0.1:5077 with sample data, isolated from the real app.
# It runs from a copy without .env, because .env holds live Stripe, LINE and SMTP keys
# and overrides every variable you set. Run again after each change to copy the new code.
#   bash testapp.sh          start, or refresh the code
#   UI=<folder> bash testapp.sh   take templates and static from a working copy, so the live app never shows half-done work
#   bash testapp.sh stop
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; SRC="$HERE/../../../webai"; APP="${TMPDIR:-/tmp}/orgchat-testapp"
mkdir -p "$APP"; APP="$(cd "$APP" && pwd -W 2>/dev/null || pwd)"
stop() { powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 5077 -State Listen -ErrorAction SilentlyContinue | % { Stop-Process -Id \$_.OwningProcess -Force }"; }
[ "$1" = stop ] && { stop; exit; }
cp "$SRC"/*.py "$APP/"; for d in db routes tasks config; do cp -r "$SRC/$d" "$APP/"; done; for d in templates static; do cp -r "${UI:-$SRC}/$d" "$APP/"; done
curl -s -o /dev/null -m 2 http://127.0.0.1:5077/login && { echo "code refreshed (run stop first if Python files changed)"; exit; }
cd "$APP" || exit 1
export DB_PATH="$APP/test.db" DATA_DIR="$APP/data" VECTOR_BACKEND=python SKIP_SYNC=1 RATELIMIT_ENABLED=false TEST_PORT=5077 PORT=5077 \
  FLASK_SECRET_KEY=test-only-key SUPERADMIN_USERS=somchai PYTHONUTF8=1
PY="$SRC/.venv/Scripts/python.exe"
[ -f test.db ] || "$PY" "$HERE/seed.py"
"$PY" app_server.py > server.log 2>&1 &
for _ in $(seq 60); do curl -s -o /dev/null -m 2 http://127.0.0.1:5077/login && { echo "ready: somchai / Passw0rd!123"; exit; }; sleep 1; done
echo "did not start, see $APP/server.log"; exit 1
