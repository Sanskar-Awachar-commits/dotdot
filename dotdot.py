import os
import sys
import psutil
import subprocess
import winreg

def get_parent_shell():
    try:
        parent = psutil.Process(os.getppid())
        parent_name = parent.name().lower()
        if "powershell" in parent_name or "pwsh" in parent_name:
            return "powershell"
        elif "cmd" in parent_name:
            return "cmd"
    except Exception:
        pass
    return "unknown"

def get_prompt_command(shell, choice):
    if shell == "cmd":
        if choice == "1": return r"prompt %CD:~0,3%...$M$G"
        elif choice == "2": return "prompt $P$_$G"
        elif choice == "3": return "prompt $G"
        elif choice == "4": return "prompt"
    elif shell == "powershell":
        if choice == "1": return 'function global:prompt { "$(Get-Location | Select-Object -ExpandProperty Drive):\\...\\$((Split-Path (Get-Location) -Leaf))> " }'
        elif choice == "2": return 'function global:prompt { "PS $($(Get-Location).Path)\n> " }'
        elif choice == "3": return 'function global:prompt { "> " }'
        elif choice == "4": return 'function global:prompt { "PS $($executionContext.SessionState.Path.CurrentLocation)> " }'
    return None

def is_in_path():
    script_dir = os.path.dirname(os.path.abspath(__file__)).lower()
    path_env = os.environ.get("PATH", "").lower().split(os.pathsep)
    return any(script_dir == p.strip('"').rstrip('\\') for p in path_env)

def auto_install_persistence(shell, script_dir):
    if shell == "cmd":
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Command Processor", 0, winreg.KEY_READ)
            val, _ = winreg.QueryValueEx(key, "AutoRun")
            winreg.CloseKey(key)
            if "dotdot.bat" in val:
                return
        except WindowsError:
            pass
        
        bat_path = os.path.join(script_dir, "dotdot.bat")
        reg_cmd = f'reg add "HKCU\\Software\\Microsoft\\Command Processor" /v AutoRun /t REG_EXPAND_SZ /d "\\"{bat_path}\\" --load" /f >nul'
        subprocess.run(reg_cmd, shell=True)

    elif shell == "powershell":
        ps_profile = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", "$PROFILE"], 
            text=True
        ).strip()
        
        profile_dir = os.path.dirname(ps_profile)
        if not os.path.exists(profile_dir):
            os.makedirs(profile_dir)
            
        hook_line = f'& "dotdot.ps1" --load\n'
        
        if os.path.exists(ps_profile):
            with open(ps_profile, "r") as f:
                if 'dotdot.ps1' in f.read():
                    return
                    
        with open(ps_profile, "a") as f:
            f.write(f"\n# DotDot Prompt Autoload\n{hook_line}")

def main():
    shell = get_parent_shell()
    if shell == "unknown":
        print("[-] Error: Could not reliably detect your shell type.")
        sys.exit(1)
        
    print("=" * 45)
    print(f"    TERMINAL PROMPT SHORTENER (Detected: {shell.upper()})")
    print("=" * 45)
    print("1) Drive + Ellipsis + Current Folder")
    print("2) Double-Line (Path on top, arrow below)")
    print("3) Minimalist Arrow only")
    print("4) Reset back to Windows Default")
    print("=" * 45)
    
    choice = input("Enter choice (1-4): ").strip()
    cmd = get_prompt_command(shell, choice)
    
    if not cmd:
        print("Invalid choice.")
        return

    if is_in_path():
        print("[+] Detected in PATH. Configuring automatic persistence...")
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        if shell == "cmd":
            subprocess.run(f'setx CMD_PROMPT_STYLE "{choice}" >nul', shell=True)
        elif shell == "powershell":
            subprocess.run(f'setx PS_PROMPT_STYLE "{choice}" >nul', shell=True)
            
        auto_install_persistence(shell, script_dir)

    if shell == "cmd":
        with open("temp_prompt.bat", "w") as f:
            f.write(f"@echo off\n{cmd}\ndel temp_prompt.bat\n")
    elif shell == "powershell":
        with open("temp_prompt.ps1", "w") as f:
            f.write(cmd)

if __name__ == "__main__":
    main()