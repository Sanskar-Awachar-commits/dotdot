@echo off
if "%1"=="--load" (
    if not "%CMD_PROMPT_STYLE%"=="" (
        if "%CMD_PROMPT_STYLE%"=="1" prompt %%CD:~0,3%%...$M$G
        if "%CMD_PROMPT_STYLE%"=="2" prompt $P$_$G
        if "%CMD_PROMPT_STYLE%"=="3" prompt $G
        if "%CMD_PROMPT_STYLE%"=="4" prompt
    )
    exit /b 0
)

if exist "%~dp0dotdot.exe" (
    "%~dp0dotdot.exe" %*
) else (
    python "%~dp0dotdot.py" %*
)

if exist temp_prompt.bat (
    call temp_prompt.bat
)