import os
import sys
import psutil

def get_parent_shell():
    try:
        # Get the process that called this script (the terminal)
        parent = psutil.Process(os.getppid())
        parent_name = parent.name().lower()
        
        if "powershell" in parent_name or "pwsh" in parent_name:
            return "powershell"
        elif "cmd" in parent_name:
            return "cmd"
    except Exception:
        pass
    return "unknown"

def main():
    shell = get_parent_shell()
    
    if shell == "unknown":
        print("[-] Error: Could not reliably detect your shell type.")
        sys.exit(1)
        
    print("=" * 45)
    print(f"  TERMINAL PROMPT SHORTENER (Detected: {shell.upper()})")
    print("=" * 45)
    print("Select a style for your new prompt:")
    print("1) Drive + Ellipsis + Current Folder  (e.g., D:\\...\\Folder>)")
    print("2) Double-Line (Path on top, type on bottom - keeps full width!)")
    print("3) Minimalist Arrow only              (e.g., >)")
    print("4) Reset back to Windows Default")
    print("=" * 45)
    
    choice = input("Enter choice (1-4): ").strip()
    
    # Generate instructions based on the shell type
    if shell == "cmd":
        if choice == "1":
            # Native CMD trick to slice current directory to drive letter, add '...', and show folder name
            cmd = r"prompt %CD:~0,3%...$M$G"
        elif choice == "2":
            cmd = "prompt $P$_$G"
        elif choice == "3":
            cmd = "prompt $G"
        elif choice == "4":
            cmd = "prompt"
        else:
            print("Invalid choice.")
            return

        # A child process cannot directly change a parent's environment variables
        with open("temp_prompt.bat", "w") as f:
            f.write(f"@echo off\n{cmd}\ndel temp_prompt.bat\n")
            
    elif shell == "powershell":
        if choice == "1":
            cmd = 'function global:prompt { "$(Get-Location | Select-Object -ExpandProperty Drive):\\...\\$((Split-Path (Get-Location) -Leaf))> " }'
        elif choice == "2":
            cmd = 'function global:prompt { "PS $($(Get-Location).Path)\n> " }'
        elif choice == "3":
            cmd = 'function global:prompt { "> " }'
        elif choice == "4":
            cmd = 'function global:prompt { "PS $($executionContext.SessionState.Path.CurrentLocation)> " }'
        else:
            print("Invalid choice.")
            return

        with open("temp_prompt.ps1", "w") as f:
            f.write(cmd)

if __name__ == "__main__":
    main()