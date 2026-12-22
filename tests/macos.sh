#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
app=build-macos/dist/jasonElectronics.app
exe="$app/Contents/MacOS/jasonElectronics"
codesign --verify --deep --strict "$app"
python3 -B tests/package_macos.py "$app"
work=$(mktemp -d)
export JE_HISTORY_DIR="$work/history" JE_PARTS_DIR="$work/parts" JE_LIVE_DIR="$work/live"
"$exe" --selftest
for test in tests/*_test.py; do
    echo "$test"
    python3 "$test" "$exe"
done
