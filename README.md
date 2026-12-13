# jasonElectronics 0.1.0

<img src="assets/icon/logo.svg" width="104" alt="jasonElectronics">

A local electronics editor and simulator for Apple Silicon Macs. Design on a
breadboard, edit the schematic, lay out a PCB and control the open document
over MCP. This independent project builds on
[designElectronics](https://github.com/rORrEtboLt/designElectronics) by Nesara Hippla.

## Build locally

Install the dependencies in the [macOS build guide](docs/BUILDING.md), then run

```sh
sh build-macos.sh
sh tests/macos.sh
open build-macos/dist/jasonElectronics.app
```

Version 0.1.0 is a source release. The macOS package is built and signed locally.
Other platform sources are inherited and untested in this version.

## Working alongside designElectronics

The first launch starts with a new project. Settings, autosave, version history,
installed parts and MCP discovery use an independent profile. Open existing
`.dez` designs and import `.dezpart` models manually. Use copies when comparing
editors, since both applications can write to the same document.

The file identifiers remain compatible with designElectronics 0.3.0.
The 74HC245 model simulates byte transfers in either direction and high impedance.
The original editor can open these projects but lacks this simulation behavior.
The model does not simulate switching delays or bus contention currents.

## MCP

Use the server name `jasonelectronics` with the full path to
`jasonElectronics.app/Contents/MacOS/jasonElectronics` as the executable.

- `--mcp --attach` requires a running jasonElectronics window.
- `--mcp --standalone` keeps edits in a separate session.
- `--mcp` attempts to attach and can start with its own document.

The inherited web sharing links target the original designElectronics web viewer.
Review a design before sharing its link. The URL fragment contains the design.

## Project

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)
