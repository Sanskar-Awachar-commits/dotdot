# dotdot: Terminal Prompt Shortener

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg?style=flat-square)](https://github.com/Sanskar-Awachar-commits/dotdot/releases)
[![Build Status](https://github.com/Sanskar-Awachar-commits/dotdot/actions/workflows/release.yml/badge.svg)](https://github.com/Sanskar-Awachar-commits/dotdot/actions/workflows/release.yml)
[![License](https://img.shields.io/badge/license-MIT-green.svg?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg?style=flat-square)](https://www.python.org/)

A lightweight, interactive utility to clean up and shorten your terminal command prompts. Works natively with **Command Prompt (CMD)**, **PowerShell / Pwsh**, **Bash**, and **Zsh**.

---

## Features

- **Multi-Shell Detection:** Automatically detects CMD, PowerShell, Bash, and Zsh.
- **Multiple Prompt Styles:** Choose between shortened ellipsis paths, two-line prompts, minimalist arrows, or original defaults.
- **Automatic Persistence:** Automatically configures your shell profiles (`$PROFILE`, CMD `AutoRun`, `~/.bashrc`, `~/.zshrc`) so your prompt choice persists permanently across restarts.
- **Zero-Config Standalone Executable:** Precompiled cross-platform standalone binaries with zero runtime dependencies.
- **`fetchd` Ecosystem Compatible:** Seamlessly synced and updated via [fetchd](https://github.com/Sanskar-Awachar-commits/fetchd).

---

## Prompt Styles

| Style | Description | Example Preview |
|---|---|---|
| **1) Shortened (Default)** | Drive letter + Ellipsis + Current directory name | `C:\...\my-project> ` |
| **2) Two-Line** | Full path on top line, input arrow on bottom | `PS C:\Projects\my-project`<br>`> ` |
| **3) Minimalist** | Clean single arrow | `> ` |
| **4) Default Reset** | Reset back to system/shell default prompt | `C:\Projects\my-project> ` |

---

## Installation

### 1. Via fetchd (Recommended)

Add `dotdot` to your `~/.config/fetchd/config.json`:

```json
{
  "repo": "Sanskar-Awachar-commits/dotdot",
  "binary_name": "dotdot",
  "env": true
}
```

Then run:
```bash
fetchd
```

---

### 2. Standalone Binaries (GitHub Releases)

Download the latest precompiled binary from [Releases](https://github.com/Sanskar-Awachar-commits/dotdot/releases/latest):

**Windows (PowerShell):**
```powershell
Invoke-WebRequest -Uri https://github.com/Sanskar-Awachar-commits/dotdot/releases/latest/download/dotdot-windows.exe -OutFile dotdot.exe
.\dotdot.exe
```

**Linux / macOS:**
```bash
curl -fsSL -o dotdot https://github.com/Sanskar-Awachar-commits/dotdot/releases/latest/download/dotdot-linux
chmod +x dotdot
./dotdot
```
*(On macOS, use `dotdot-macos`)*

---

### 3. One-Line Installer Script

**Windows (PowerShell):**
```powershell
irm https://raw.githubusercontent.com/Sanskar-Awachar-commits/dotdot/main/install.ps1 | iex
```

**Linux / macOS:**
```bash
curl -fsSL https://raw.githubusercontent.com/Sanskar-Awachar-commits/dotdot/main/install.sh | bash
```

---

### 4. From Source

```bash
git clone https://github.com/Sanskar-Awachar-commits/dotdot.git
cd dotdot
pip install psutil
python dotdot.py
```

---

## Usage

Simply run `dotdot` from any terminal:

```bash
# Interactive menu
dotdot

# Non-interactive: Apply specific style (1-4)
dotdot --style 1

# Check current configuration and persistence status
dotdot --status

# Explicitly target a specific shell
dotdot --shell powershell --style 2

# Install / update shell persistence hooks
dotdot --install

# Display version
dotdot --version
```

---

## License

MIT License. See [LICENSE](LICENSE) for details.