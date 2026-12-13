#!/bin/sh
set -eu
cd "$(dirname "$0")"
rev=6850f071849216643cb5f65194bd017fb71e8535
if [ ! -d external/SDL_ttf ]; then
    git clone --no-checkout https://github.com/libsdl-org/SDL_ttf.git external/SDL_ttf
    git -C external/SDL_ttf checkout --detach "$rev"
fi
if [ "$(git -C external/SDL_ttf rev-parse HEAD)" != "$rev" ]; then
    echo "Expected SDL_ttf at $rev in external/SDL_ttf" >&2
    exit 1
fi
cmake -DCMAKE_OSX_ARCHITECTURES=arm64 -S external/SDL_ttf -B build-macos/ttf -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$PWD/build-macos/deps" -DSDLTTF_SAMPLES=OFF -DSDLTTF_VENDORED=OFF -DBUILD_SHARED_LIBS=OFF
cmake --build build-macos/ttf --target install -j 4
cmake -DCMAKE_OSX_ARCHITECTURES=arm64 -S . -B build-macos -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="$PWD/build-macos/deps"
cmake --build build-macos -j 5

python3 tools/package_macos.py
