#!/usr/bin/env bash
# Demo OrgChat on http://127.0.0.1:5078 with a realistic company (16 people, a few weeks of use).
# Separate from testapp.sh (5077), which the flow tests rely on. Never touches the real app or its .env.
#   bash demo.sh           start (first run builds the data)
#   bash demo.sh reset     wipe the demo data and start again
#   UI=<folder> bash demo.sh   take templates and static from a working copy
#   bash demo.sh stop
HERE="$(cd "$(dirname "$0")" && pwd -W 2>/dev/null || pwd)"; SRC="$HERE/../../../webai"; APP="${TMPDIR:-/tmp}/orgchat-demo"
mkdir -p "$APP"; APP="$(cd "$APP" && pwd -W 2>/dev/null || pwd)"
stop() { powershell -NoProfile -Command "Get-NetTCPConnection -LocalPort 5078 -State Listen -ErrorAction SilentlyContinue | % { Stop-Process -Id \$_.OwningProcess -Force }"; }
[ "$1" = stop ] && { stop; exit; }
[ "$1" = reset ] && { stop; rm -rf "$APP/demo.db" "$APP/data"; }
cp "$SRC"/*.py "$APP/"; for d in db routes tasks config; do cp -r "$SRC/$d" "$APP/"; done; for d in templates static; do cp -r "${UI:-$SRC}/$d" "$APP/"; done
curl -s -o /dev/null -m 2 http://127.0.0.1:5078/login && { echo "code refreshed: http://127.0.0.1:5078  somchai / Passw0rd!123"; exit; }
cd "$APP" || exit 1
export DB_PATH="$APP/demo.db" DATA_DIR="$APP/data" VECTOR_BACKEND=python SKIP_SYNC=1 RATELIMIT_ENABLED=false TEST_PORT=5078 PORT=5078 \
  FLASK_SECRET_KEY=demo-only-key SUPERADMIN_USERS=somchai PYTHONUTF8=1
PY="$SRC/.venv/Scripts/python.exe"
[ -f demo.db ] || "$PY" "$HERE/demo_seed.py"
"$PY" app_server.py > server.log 2>&1 &
for _ in $(seq 60); do curl -s -o /dev/null -m 2 http://127.0.0.1:5078/login && { echo "ready: http://127.0.0.1:5078  somchai / Passw0rd!123 (ทุกคนใช้รหัสเดียวกัน)"; exit; }; sleep 1; done
echo "did not start, see $APP/server.log"; exit 1
