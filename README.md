# DotDot: Terminal Prompt Shortener

A lightweight, interactive utility to clean up and shorten your Windows command line prompts. Works natively with both **Command Prompt (CMD)** and **PowerShell**.

## Features
* Auto-detects CMD or PowerShell.
* Gives you multiple prompt styles (Minimalist, Double-Line, Drive + Ellipsis).
* Easy reset to Windows defaults.
* **Automatic Persistence:** Saves your preferred style permanently across terminal restarts and computer reboots if installed to your system PATH.
* **Zero-Config Sharing:** Works immediately on the current session if run locally outside the system PATH.

## Installation & Setup

This project requires Python and the `psutil` library. 

1. Install the requirement:
   ```bash
   pip install psutil

2. **Add to PATH (Recommended for Persistence):** 
   Add the folder containing this repository to your Windows Path environment variable. This allows you to run the tool globally from any directory and enables automatic prompt persistence across reboots.

## Usage

Simply open your terminal in any directory and type:
```bash
dotdot
```
* **If installed in PATH:** The utility will prompt you to select a style, apply it instantly, and automatically configure your shell settings so that your selection persists permanently in all future terminal windows.
* **If run locally (Not in PATH):** The utility changes the prompt for the current terminal session only.