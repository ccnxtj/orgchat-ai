#!/usr/bin/env bash
# run.sh <out> "item|item" [cols] [crop-left] : refresh the test app, screenshot screens, join them into <out>/grid.png
cd "$(dirname "$0")/../../../.." || exit; export PYTHONIOENCODING=utf-8; T=.claude/skills/clean-ui/tools
(cd webai && python tools/update_asset_versions.py >/dev/null); bash .claude/skills/clean-ui/testapp.sh | tail -1
rm -f "$1"/m*.png; ITEMS="$2" node $T/many.mjs "$1" "" http://127.0.0.1:5077/
webai/.venv/Scripts/python.exe $T/grid.py "$1" "${3:-2}" "${W:-960}" "${4:-0}"
