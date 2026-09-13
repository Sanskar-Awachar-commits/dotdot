#!/usr/bin/env python3
"""
DotDot: Minimalist Terminal Prompt Shortener
Clean up and shorten your command line prompts with instant switching and seamless cross-session persistence.
Supports PowerShell, CMD, Bash, and Zsh.
"""

import argparse
import os
import platform
import re
import subprocess
import sys

try:
    import psutil
except ImportError:
    psutil = None

if platform.system().lower() == "windows":
    try:
        import winreg
    except ImportError:
        winreg = None
else:
    winreg = None

__version__ = "1.1.0"

CONFIG_FILE = os.path.expanduser("~/.dotdot")

STYLE_DESCRIPTIONS = {
    "1": "Drive:\\...\\folder>   (Short)",
    "2": "PS Path\\n>           (Two-line)",
    "3": ">                    (Minimal)",
    "4": "Default              (Reset)",
}

STYLE_NAMES = {
    "1": "Short (Drive:\\...\\folder>)",
    "2": "Two-line (PS Path\\n>)",
    "3": "Minimal (>)",
    "4": "Shell Default",
}

POWERSHELL_HOOK = """# DotDot Prompt Hook
function global:prompt {
    $cfg = "$HOME\\.dotdot"
    $style = if (Test-Path $cfg) { (Get-Content $cfg -Raw -ErrorAction SilentlyContinue).Trim() } else { "1" }
    switch ($style) {
        "1" {
            $loc = $executionContext.SessionState.Path.CurrentLocation
            $drive = if ($loc.Drive) { "$($loc.Drive.Name):\\" } else { "" }
            $leaf = Split-Path $loc.Path -Leaf
            if ($loc.Path -eq $drive -or $loc.Path -eq "$($loc.Drive.Name):" -or -not $leaf) {
                "$($loc.Path)> "
            } else {
                "$drive...\\$leaf> "
            }
        }
        "2" { "PS $($executionContext.SessionState.Path.CurrentLocation)`n> " }
        "3" { "> " }
        "4" { "PS $($executionContext.SessionState.Path.CurrentLocation)> " }
        default { "PS $($executionContext.SessionState.Path.CurrentLocation)> " }
    }
}
"""

BASH_HOOK = """# DotDot Prompt Hook
__dotdot_prompt() {
    local s="1"
    [ -f "$HOME/.dotdot" ] && s=$(cat "$HOME/.dotdot" 2>/dev/null)
    case "$s" in
        1) PS1='\\W \\$ ' ;;
        2) PS1='\\w\\n\\$ ' ;;
        3) PS1='\\$ ' ;;
        4) unset PS1 ;;
        *) PS1='\\W \\$ ' ;;
    esac
}
if [[ ! "$PROMPT_COMMAND" =~ __dotdot_prompt ]]; then
    PROMPT_COMMAND="__dotdot_prompt${PROMPT_COMMAND:+; $PROMPT_COMMAND}"
fi
"""

ZSH_HOOK = """# DotDot Prompt Hook
__dotdot_precmd() {
    local s="1"
    [ -f "$HOME/.dotdot" ] && s=$(cat "$HOME/.dotdot" 2>/dev/null)
    case "$s" in
        1) PROMPT='%1d %# ' ;;
        2) PROMPT='%d
%# ' ;;
        3) PROMPT='%# ' ;;
        4) unset PROMPT ;;
        *) PROMPT='%1d %# ' ;;
    esac
}
autoload -Uz add-zsh-hook 2>/dev/null
add-zsh-hook precmd __dotdot_precmd 2>/dev/null || precmd() { __dotdot_precmd; }
"""


def get_current_style():
    """Read the active style from config file."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content in STYLE_DESCRIPTIONS:
                    return content
        except Exception:
            pass
    return "1"


def set_current_style(style):
    """Save style to ~/.dotdot config file."""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            f.write(str(style) + "\n")
        return True
    except Exception as e:
        print(f"[-] Failed to write config file: {e}")
        return False


def get_parent_shell():
    """Detect active shell from parent processes or environment."""
    if psutil:
        try:
            current_proc = psutil.Process(os.getpid())
            for p in current_proc.parents():
                name = p.name().lower()
                if "pwsh" in name or "powershell" in name:
                    return "powershell"
                elif "cmd" in name:
                    return "cmd"
                elif "zsh" in name:
                    return "zsh"
                elif "bash" in name:
                    return "bash"
                elif "fish" in name:
                    return "fish"
        except Exception:
            pass

    if platform.system().lower() == "windows":
        return "powershell" if "PSModulePath" in os.environ else "cmd"

    shell_env = os.environ.get("SHELL", "").lower()
    if "zsh" in shell_env:
        return "zsh"
    return "bash"


def get_powershell_profile_paths():
    """Retrieve all candidate PowerShell profile paths."""
    paths = set()
    home = os.path.expanduser("~")

    doc_roots = [
        os.path.join(home, "OneDrive", "Documents"),
        os.path.join(home, "Documents"),
    ]

    for doc in doc_roots:
        paths.add(os.path.join(doc, "PowerShell", "Microsoft.PowerShell_profile.ps1"))
        paths.add(os.path.join(doc, "PowerShell", "profile.ps1"))
        paths.add(os.path.join(doc, "WindowsPowerShell", "Microsoft.PowerShell_profile.ps1"))
        paths.add(os.path.join(doc, "WindowsPowerShell", "profile.ps1"))

    # Also query pwsh/powershell executables if available
    for ps_bin in ["pwsh", "powershell"]:
        try:
            out = subprocess.check_output(
                [ps_bin, "-NoProfile", "-Command", "$PROFILE.CurrentUserCurrentHost; $PROFILE.CurrentUserAllHosts"],
                text=True,
                stderr=subprocess.DEVNULL,
                timeout=2,
            ).strip()
            for line in out.splitlines():
                line = line.strip()
                if line:
                    paths.add(line)
        except Exception:
            pass

    return [p for p in paths if p]


def update_file_with_hook(filepath, hook_code, header_marker="# Dot"):
    """Replace existing dotdot hook or append to rc/profile file."""
    content = ""
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception:
            content = ""

    # Clean up any previous hook blocks
    pattern = r"#\s*Dot(Dot)?\s*Prompt.*?(?=\n\s*\n|\Z)"
    cleaned = re.sub(pattern, "", content, flags=re.DOTALL).strip()

    new_content = (cleaned + "\n\n" + hook_code.strip() + "\n") if cleaned else (hook_code.strip() + "\n")

    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)
        return True
    except Exception:
        return False


def install_persistence(shell=None):
    """Install auto-run prompt hooks for shells."""
    is_windows = platform.system().lower() == "windows"
    success = False

    if is_windows:
        # 1. Install PowerShell hooks to all found profile locations
        for ppath in get_powershell_profile_paths():
            # Only update if profile file exists or its parent directory exists
            pdir = os.path.dirname(ppath)
            if os.path.exists(pdir) or os.path.exists(ppath):
                if update_file_with_hook(ppath, POWERSHELL_HOOK):
                    success = True

        # 2. Configure CMD AutoRun
        if winreg:
            cmd_hook = 'if exist "%USERPROFILE%\\.dotdot" (for /f "usebackq delims=" %i in ("%USERPROFILE%\\.dotdot") do @if "%i"=="1" (prompt $M...$G) else if "%i"=="2" (prompt $P$_$G) else if "%i"=="3" (prompt $G) else if "%i"=="4" (prompt))'
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Command Processor",
                    0,
                    winreg.KEY_READ | winreg.KEY_WRITE,
                )
                try:
                    val, _ = winreg.QueryValueEx(key, "AutoRun")
                except WindowsError:
                    val = ""

                if "dotdot" not in val.lower():
                    new_val = f"{val} & {cmd_hook}".strip("& ")
                    winreg.SetValueEx(key, "AutoRun", 0, winreg.REG_EXPAND_SZ, new_val)
                winreg.CloseKey(key)
                success = True
            except WindowsError:
                pass

    # Bash / Zsh
    bashrc = os.path.expanduser("~/.bashrc")
    if os.path.exists(os.path.dirname(bashrc)):
        if update_file_with_hook(bashrc, BASH_HOOK):
            success = True

    zshrc = os.path.expanduser("~/.zshrc")
    if os.path.exists(os.path.dirname(zshrc)):
        if update_file_with_hook(zshrc, ZSH_HOOK):
            success = True

    return success


def apply_style(style_choice, silent=False):
    """Apply a prompt style immediately and configure persistence."""
    style_choice = str(style_choice).strip()
    if style_choice not in STYLE_DESCRIPTIONS:
        print(f"[-] Invalid style: {style_choice}. Choose 1, 2, 3, or 4.")
        return False

    set_current_style(style_choice)
    install_persistence()

    if not silent:
        print(f"[dotdot] Style {style_choice} applied ({STYLE_NAMES.get(style_choice, '')}).")
    return True


def show_status():
    """Print clean, concise configuration status."""
    active_style = get_current_style()
    shell = get_parent_shell()
    print("dotdot status:")
    print(f"  Active Style   : {active_style} - {STYLE_NAMES.get(active_style, 'Unknown')}")
    print(f"  Config File    : {CONFIG_FILE}")
    print(f"  Detected Shell : {shell.upper()}")


def interactive_menu():
    """Display clean, compact interactive menu."""
    active = get_current_style()
    print("dotdot prompt styles:")
    for k, v in STYLE_DESCRIPTIONS.items():
        marker = " *" if k == active else "  "
        print(f"{marker}{k}) {v}")
    
    try:
        choice = input("\nSelect [1-4]: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        return

    if not choice:
        return

    apply_style(choice)


def main():
    parser = argparse.ArgumentParser(
        prog="dotdot",
        description="Clean up and shorten your terminal command prompt with automatic persistence.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "choice",
        nargs="?",
        default=None,
        help="Style number (1-4) or command ('status', 'install')",
    )
    parser.add_argument(
        "--style", "-s",
        choices=["1", "2", "3", "4"],
        help="Apply style (1: Short, 2: Two-line, 3: Minimal, 4: Reset)",
    )
    parser.add_argument(
        "--install", "-i",
        action="store_true",
        help="Install shell persistence hooks",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show current configuration and status",
    )
    parser.add_argument(
        "--version", "-v",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    args = parser.parse_args()

    # Handle commands/flags
    if args.status or (args.choice and args.choice.lower() == "status"):
        show_status()
        return

    if args.install or (args.choice and args.choice.lower() == "install"):
        if install_persistence():
            print("[dotdot] Shell hooks installed successfully.")
        else:
            print("[dotdot] Failed to install hooks.")
        return

    # Handle direct style argument
    choice = args.style or args.choice
    if choice:
        choice_lower = choice.lower()
        alias_map = {
            "1": "1", "short": "1", "s": "1",
            "2": "2", "twoline": "2", "two-line": "2", "2line": "2", "double": "2",
            "3": "3", "minimal": "3", "min": "3", "arrow": "3",
            "4": "4", "default": "4", "reset": "4", "normal": "4",
        }
        if choice_lower in alias_map:
            apply_style(alias_map[choice_lower])
        else:
            print(f"[-] Unknown option or style: '{choice}'. Use 1, 2, 3, or 4.")
        return

    # Interactive menu
    interactive_menu()


if __name__ == "__main__":
    main()