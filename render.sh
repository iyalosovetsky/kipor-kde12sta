#!/bin/sh
# Перемалювати схему: schema.py → schema.svg → schema.png (headless Chrome).
set -e
cd "$(dirname "$0")"
python3 schema.py schema.svg
P="$HOME/.cache/kipor-schema-chrome"   # не /tmp: там RAM
rm -rf "$P"
google-chrome --headless=new --no-first-run --disable-gpu --hide-scrollbars \
  --user-data-dir="$P" --window-size=2500,4530 --force-device-scale-factor=1 \
  --screenshot="$PWD/schema.png" "file://$PWD/schema.svg" >/dev/null 2>&1
rm -rf "$P"
ls -l schema.svg schema.png
