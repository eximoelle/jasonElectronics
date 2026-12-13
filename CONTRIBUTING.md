# Contributing to jasonElectronics

Base changes on main. Describe what changed and include the results of
`sh tests/macos.sh`. Keep test data independent of personal projects and profiles.
The [build guide](docs/BUILDING.md) includes the optional compatibility test.

## Bringing in upstream changes

The initial fork includes the 74HC245 work in commit `203d129`.
To inspect later changes from a fresh clone, run

```sh
git remote add upstream https://github.com/rORrEtboLt/designElectronics.git
git fetch upstream --no-tags
git log --oneline main..upstream/main
```

Review each candidate's license, changes and dependencies. Cherry-pick selected
commits on a topic branch and retest file exchange, profile separation and MCP.
Keep upstream attribution intact. This project publishes source only.
