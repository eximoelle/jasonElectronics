# Building jasonElectronics 0.1.1

Use an Apple Silicon Mac with Xcode Command Line Tools, Git, Python 3 and
Homebrew under `/opt/homebrew`. From a native arm64 terminal run

```sh
brew install cmake ninja sdl3 freetype harfbuzz pkgconf brotli
git clone https://github.com/eximoelle/jasonElectronics.git
cd jasonElectronics
sh build-macos.sh
sh tests/macos.sh
```

The first build downloads SDL_ttf at commit
`6850f071849216643cb5f65194bd017fb71e8535` into `external/SDL_ttf`.
The original development build used SDL3 3.4.20. The script compiles SDL_ttf
locally, builds Release for arm64, bundles Homebrew libraries, applies an
ad hoc signature and verifies it. Rebuilding replaces the generated application
in `build-macos/dist`. Copy the whole bundle elsewhere to keep a build.

## Verify the package

Tests write temporary files and use local sockets. Run them in a normal
macOS terminal with a writable user profile. The GitHub test uses a mock API.
To check two-way exchange with an installed copy of designElectronics 0.3.0 run

```sh
python3 tests/compatibility_test.py \
  build-macos/dist/jasonElectronics.app/Contents/MacOS/jasonElectronics \
  /Applications/designElectronics.app/Contents/MacOS/designElectronics
```

For manual testing, open distinct disposable documents in both editors.
Connect with `--mcp --attach`, check the title via `get_design` and add a resistor.
Only the jasonElectronics window should change. Close it and check that
`--attach` fails while only the original is running.

For isolated tests override `JE_HISTORY_DIR`, `JE_PARTS_DIR` and `JE_LIVE_DIR`.
These overrides do not redirect settings or autosave.

## Refresh the app icon

After editing `src/logo.cpp`, build once and run

```sh
build-macos/jasonElectronics.app/Contents/MacOS/jasonElectronics --export-logo assets/icon
python3 tools/icon_macos.py
sh build-macos.sh
```
