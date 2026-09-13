---
name: fetchd-sync
description: >-
  Guides the registration and configuration of projects with the fetchd utility
  (https://github.com/Sanskar-Awachar-commits/fetchd). Use this skill when creating
  or finalizing CLI utilities or tools to generate fetchd project configuration snippets
  and GitHub Actions release workflows.
---

# fetchd Project Integration Skill

`fetchd` is a personal binary sync daemon that automatically keeps CLI tools and utilities up to date across machines.

## How fetchd Works
- Downloads compiled binaries from GitHub Releases (`dotdot-linux`, `dotdot-macos`, `dotdot-windows.exe`).
- Falls back to `git clone` and `build_command` if no release binary exists.
- Hot-swaps running binaries atomically.
- Whitelists utilities marked with `"env": true` into `~/programs/bin` and exports them in `.env` and `PATH`.

---

## Adding a Project to fetchd

When registering `dotdot` with `fetchd`:

```json
{
  "repo": "Sanskar-Awachar-commits/dotdot",
  "binary_name": "dotdot",
  "env": true,
  "build_command": "pyinstaller --onefile --name dotdot dotdot.py && cp dist/dotdot ."
}
```
