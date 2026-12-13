#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
app=build-macos/dist/jasonElectronics.app
exe="$app/Contents/MacOS/jasonElectronics"
codesign --verify --deep --strict "$app"
for f in "$exe" "$app"/Contents/Frameworks/*; do
    lipo -verify_arch arm64 "$f"
    if otool -L "$f" | grep -E '^[[:space:]]+(/opt/homebrew|.*build-carrera)'; then exit 1; fi
done
work=$(mktemp -d)
export JE_HISTORY_DIR="$work/history" JE_PARTS_DIR="$work/parts" JE_LIVE_DIR="$work/live"
"$exe" --selftest
for test in tests/*_test.py; do
    echo "$test"
    python3 "$test" "$exe"
done
