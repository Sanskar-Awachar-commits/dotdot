# dotdot: Minimalist Terminal Prompt Shortener

[![Version](https://img.shields.io/badge/version-1.1.0-blue.svg?style=flat-square)](https://github.com/Sanskar-Awachar-commits/dotdot/releases)
[![Build Status](https://github.com/Sanskar-Awachar-commits/dotdot/actions/workflows/release.yml/badge.svg)](https://github.com/Sanskar-Awachar-commits/dotdot/actions/workflows/release.yml)
[![License](https://img.shields.io/badge/license-MIT-green.svg?style=flat-square)](LICENSE)

A clean, instant terminal prompt shortener for **PowerShell**, **CMD**, **Bash**, and **Zsh**.

- ⚡ **Instant Switching:** Changes take effect immediately in your active shell window and all open tabs.
- 🔄 **Cross-Session Persistence:** Automatically synchronizes with your shell profile without clutter.
- 🎯 **Zero Friction:** Use `dot 1`, `dot 2`, `dot 3`, or interactive `dot`.

---

## Prompt Styles

| Style | Description | Preview |
|---|---|---|
| **1) Shortened (Default)** | Drive letter + Ellipsis + Folder name | `D:\...\dotdot> ` |
| **2) Two-Line** | Full path on top, prompt arrow below | `PS D:\Projects\dotdot`<br>`> ` |
| **3) Minimalist** | Clean single arrow | `> ` |
| **4) Shell Default** | Reset back to standard shell prompt | `PS D:\Projects\dotdot> ` |

---

## Quick Usage

```bash
# Interactive menu
dot

# Instant style selection (1, 2, 3, or 4)
dot 1
dot 2
dot 3
dot 4

# Check current configuration
dot status
```

*(Both `dot` and `dotdot` commands are supported)*

---

## Installation

### 1. Via fetchd (Recommended)
Add to your `~/.config/fetchd/config.json`:

```json
{
  "repo": "Sanskar-Awachar-commits/dotdot",
  "binary_name": "dotdot",
  "env": true
}
```

### 2. One-Line Installer

**Windows (PowerShell):**
```powershell
irm https://raw.githubusercontent.com/Sanskar-Awachar-commits/dotdot/main/install.ps1 | iex
```

**Linux / macOS:**
```bash
curl -fsSL https://raw.githubusercontent.com/Sanskar-Awachar-commits/dotdot/main/install.sh | bash
```

---

## License

MIT License. See [LICENSE](LICENSE) for details.