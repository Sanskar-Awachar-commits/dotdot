#!/usr/bin/env python3
"""
DotDot: Terminal Prompt Shortener
A lightweight utility to clean up and shorten your command line prompts.
Supports CMD, PowerShell, Bash, and Zsh with automatic cross-session persistence.
"""

import argparse
import os
import platform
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

__version__ = "1.0.0"

PROMPT_OPTIONS = {
    "cmd": {
        "1": r"prompt %CD:~0,3%...$M$G",
        "2": "prompt $P$_$G",
        "3": "prompt $G",
        "4": "prompt",
    },
    "powershell": {
        "1": 'function global:prompt { "$(Get-Location | Select-Object -ExpandProperty Drive):\\...\\$((Split-Path (Get-Location) -Leaf))> " }',
        "2": 'function global:prompt { "PS $($(Get-Location).Path)\n> " }',
        "3": 'function global:prompt { "> " }',
        "4": 'function global:prompt { "PS $($executionContext.SessionState.Path.CurrentLocation)> " }',
    },
    "bash": {
        "1": r"export PS1='\W \$ '",
        "2": r"export PS1='\w\n\$ '",
        "3": r"export PS1='\$ '",
        "4": r"unset PS1",
    },
    "zsh": {
        "1": r"export PROMPT='%1d %# '",
        "2": r"export PROMPT='%d\n%# '",
        "3": r"export PROMPT='%# '",
        "4": r"unset PROMPT",
    },
}

STYLE_DESCRIPTIONS = {
    "1": "Drive + Ellipsis + Current Folder  (e.g., C:\\...\\my-project>)",
    "2": "Double-Line (Full path on top, arrow below)",
    "3": "Minimalist (Arrow only: >)",
    "4": "Reset back to Shell / Windows Default",
}


def get_parent_shell():
    """Detect the active shell by inspecting parent process hierarchy."""
    if not psutil:
        if platform.system().lower() == "windows":
            return "powershell" if "PSModulePath" in os.environ else "cmd"
        return "bash"

    try:
        current_proc = psutil.Process(os.getpid())
        parents = current_proc.parents()
        for p in parents:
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


def get_prompt_command(shell, choice):
    """Retrieve prompt setting command string for the given shell and style choice."""
    shell_key = "powershell" if shell in ("powershell", "pwsh") else shell
    styles = PROMPT_OPTIONS.get(shell_key, PROMPT_OPTIONS["bash"])
    return styles.get(str(choice))


def is_in_path():
    """Check if the directory containing dotdot is present in PATH."""
    exec_dir = os.path.dirname(os.path.abspath(sys.argv[0])).lower()
    path_dirs = [p.strip('"').rstrip('\\').rstrip('/').lower() for p in os.environ.get("PATH", "").split(os.pathsep) if p.strip()]
    return exec_dir in path_dirs


def get_powershell_profile_path():
    """Retrieve the PowerShell profile path safely."""
    try:
        ps_cmd = "pwsh" if subprocess.run("pwsh -v", shell=True, capture_output=True).returncode == 0 else "powershell"
        profile_path = subprocess.check_output(
            [ps_cmd, "-NoProfile", "-Command", "$PROFILE"],
            text=True,
            stderr=subprocess.DEVNULL
        ).strip()
        return profile_path
    except Exception:
        home = os.path.expanduser("~")
        return os.path.join(home, "Documents", "WindowsPowerShell", "Microsoft.PowerShell_profile.ps1")


def install_persistence(shell, style_choice=None):
    """Install auto-run hooks for shell prompt persistence across sessions."""
    is_windows = platform.system().lower() == "windows"
    script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))

    if shell == "cmd" and is_windows and winreg:
        if style_choice:
            try:
                subprocess.run(f'setx CMD_PROMPT_STYLE "{style_choice}" >nul', shell=True)
            except Exception:
                pass

        bat_path = os.path.join(script_dir, "dotdot.bat")
        hook_str = f'"{bat_path}" --load' if os.path.exists(bat_path) else 'if defined CMD_PROMPT_STYLE (if "%CMD_PROMPT_STYLE%"=="1" prompt %CD:~0,3%...$M$G & if "%CMD_PROMPT_STYLE%"=="2" prompt $P$_$G & if "%CMD_PROMPT_STYLE%"=="3" prompt $G & if "%CMD_PROMPT_STYLE%"=="4" prompt)'
        
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Command Processor", 0, winreg.KEY_READ | winreg.KEY_WRITE)
            try:
                val, _ = winreg.QueryValueEx(key, "AutoRun")
            except WindowsError:
                val = ""
            
            if "dotdot" not in val and "CMD_PROMPT_STYLE" not in val:
                new_val = f"{val} & {hook_str}".strip("& ")
                winreg.SetValueEx(key, "AutoRun", 0, winreg.REG_EXPAND_SZ, new_val)
            winreg.CloseKey(key)
            return True
        except WindowsError:
            reg_cmd = f'reg add "HKCU\\Software\\Microsoft\\Command Processor" /v AutoRun /t REG_EXPAND_SZ /d "{hook_str}" /f >nul'
            subprocess.run(reg_cmd, shell=True)
            return True

    elif shell in ("powershell", "pwsh"):
        if style_choice and is_windows:
            try:
                subprocess.run(f'setx PS_PROMPT_STYLE "{style_choice}" >nul', shell=True)
            except Exception:
                pass

        profile_path = get_powershell_profile_path()
        profile_dir = os.path.dirname(profile_path)
        if profile_dir and not os.path.exists(profile_dir):
            os.makedirs(profile_dir, exist_ok=True)

        hook_code = (
            "\n# DotDot Prompt Autoload\n"
            "if ($env:PS_PROMPT_STYLE -eq '1') { function global:prompt { \"$((Get-Location | Select-Object -ExpandProperty Drive).Name):\\...\\$((Split-Path (Get-Location) -Leaf))> \" } }\n"
            "elseif ($env:PS_PROMPT_STYLE -eq '2') { function global:prompt { \"PS $($(Get-Location).Path)`n> \" } }\n"
            "elseif ($env:PS_PROMPT_STYLE -eq '3') { function global:prompt { \"> \" } }\n"
            "elseif ($env:PS_PROMPT_STYLE -eq '4') { function global:prompt { \"PS $($executionContext.SessionState.Path.CurrentLocation)> \" } }\n"
        )

        existing_content = ""
        if os.path.exists(profile_path):
            with open(profile_path, "r", encoding="utf-8", errors="ignore") as f:
                existing_content = f.read()

        if "DotDot Prompt Autoload" not in existing_content and "PS_PROMPT_STYLE" not in existing_content:
            with open(profile_path, "a", encoding="utf-8") as f:
                f.write(hook_code)
        return True

    elif shell == "bash":
        rc_file = os.path.expanduser("~/.bashrc")
        hook_code = '\n# DotDot Prompt Autoload\nif [ -f "$HOME/.dotdot_prompt" ]; then . "$HOME/.dotdot_prompt"; fi\n'
        if os.path.exists(rc_file):
            with open(rc_file, "r", encoding="utf-8", errors="ignore") as f:
                if "DotDot" in f.read():
                    return True
        with open(rc_file, "a", encoding="utf-8") as f:
            f.write(hook_code)
        return True

    elif shell == "zsh":
        rc_file = os.path.expanduser("~/.zshrc")
        hook_code = '\n# DotDot Prompt Autoload\nif [ -f "$HOME/.dotdot_prompt" ]; then . "$HOME/.dotdot_prompt"; fi\n'
        if os.path.exists(rc_file):
            with open(rc_file, "r", encoding="utf-8", errors="ignore") as f:
                if "DotDot" in f.read():
                    return True
        with open(rc_file, "a", encoding="utf-8") as f:
            f.write(hook_code)
        return True

    return False


def apply_prompt_choice(shell, choice):
    """Save style configuration and produce temporary execution script."""
    cmd = get_prompt_command(shell, choice)
    if not cmd:
        print(f"[-] Invalid choice: {choice}")
        return False

    is_windows = platform.system().lower() == "windows"

    # Configure persistence
    install_persistence(shell, style_choice=choice)

    # Write immediate session script
    if shell == "cmd":
        with open("temp_prompt.bat", "w", encoding="utf-8") as f:
            f.write(f"@echo off\n{cmd}\ndel temp_prompt.bat >nul 2>&1\n")
    elif shell in ("powershell", "pwsh"):
        with open("temp_prompt.ps1", "w", encoding="utf-8") as f:
            f.write(cmd)
    else:
        with open("temp_prompt.sh", "w", encoding="utf-8") as f:
            f.write(f"{cmd}\n")
        dotdot_prompt_file = os.path.expanduser("~/.dotdot_prompt")
        with open(dotdot_prompt_file, "w", encoding="utf-8") as f:
            f.write(f"{cmd}\n")

    return True


def handle_load(shell):
    """Fast hook executed by shell profiles on startup."""
    if shell == "cmd":
        style = os.environ.get("CMD_PROMPT_STYLE")
        if style:
            cmd = get_prompt_command("cmd", style)
            if cmd:
                print(cmd)
    elif shell in ("powershell", "pwsh"):
        style = os.environ.get("PS_PROMPT_STYLE")
        if style:
            cmd = get_prompt_command("powershell", style)
            if cmd:
                print(cmd)


def print_status(shell):
    """Display current detection and persistence status."""
    print("=" * 50)
    print("           DOTDOT STATUS & CONFIGURATION")
    print("=" * 50)
    print(f"Detected Shell     : {shell.upper()}")
    print(f"Platform           : {platform.system()} ({platform.release()})")
    print(f"In PATH            : {'Yes' if is_in_path() else 'No'}")
    
    if platform.system().lower() == "windows":
        cmd_style = os.environ.get("CMD_PROMPT_STYLE", "Not set")
        ps_style = os.environ.get("PS_PROMPT_STYLE", "Not set")
        print(f"CMD_PROMPT_STYLE   : {cmd_style}")
        print(f"PS_PROMPT_STYLE    : {ps_style}")
    else:
        dotdot_file = os.path.expanduser("~/.dotdot_prompt")
        print(f"Prompt File (~/.dotdot_prompt): {'Exists' if os.path.exists(dotdot_file) else 'Not created'}")
    print("=" * 50)


def interactive_menu(shell):
    """Display interactive styling menu."""
    print("=" * 55)
    print(f"    DOTDOT - TERMINAL PROMPT SHORTENER (v{__version__})")
    print(f"    Detected Shell: {shell.upper()}")
    print("=" * 55)
    for k, v in STYLE_DESCRIPTIONS.items():
        print(f"  {k}) {v}")
    print("=" * 55)

    try:
        choice = input("Enter choice (1-4): ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nOperation cancelled.")
        return

    if choice not in STYLE_DESCRIPTIONS:
        print("[-] Invalid choice.")
        return

    if apply_prompt_choice(shell, choice):
        print(f"[+] Applied style #{choice} ({STYLE_DESCRIPTIONS[choice].split('(')[0].strip()}).")
        print("[+] Automatic persistence configured for future terminal sessions.")


def main():
    parser = argparse.ArgumentParser(
        prog="dotdot",
        description="Clean up and shorten your terminal command prompt with automatic persistence.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version", "-v",
        action="version",
        version=f"%(prog)s {__version__}",
        help="Show program version and exit."
    )
    parser.add_argument(
        "--style", "-s",
        choices=["1", "2", "3", "4"],
        help="Apply a style non-interactively (1: Short, 2: Two-Line, 3: Minimal, 4: Reset)."
    )
    parser.add_argument(
        "--shell",
        choices=["cmd", "powershell", "pwsh", "bash", "zsh"],
        help="Explicitly override the shell target."
    )
    parser.add_argument(
        "--load",
        action="store_true",
        help="Evaluate prompt configuration for shell profile startup hooks."
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="Install shell profile auto-load hooks for persistence."
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Display current prompt configuration and persistence status."
    )

    args = parser.parse_args()

    detected_shell = args.shell if args.shell else get_parent_shell()

    if args.load:
        handle_load(detected_shell)
        return

    if args.status:
        print_status(detected_shell)
        return

    if args.install:
        if install_persistence(detected_shell):
            print(f"[+] Persistence hooks installed for {detected_shell.upper()}.")
        else:
            print(f"[-] Failed to install persistence for {detected_shell.upper()}.")
        return

    if args.style:
        if apply_prompt_choice(detected_shell, args.style):
            print(f"[+] Style #{args.style} applied for {detected_shell.upper()}.")
        return

    # Default to interactive menu
    interactive_menu(detected_shell)


if __name__ == "__main__":
    main()