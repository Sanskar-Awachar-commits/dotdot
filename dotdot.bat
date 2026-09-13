@echo off
setlocal enabledelayedexpansion

set "EXE_PATH=%~dp0dotdot.exe"
set "PY_PATH=%~dp0dotdot.py"

if exist "%EXE_PATH%" (
    "%EXE_PATH%" %*
) else if exist "%PY_PATH%" (
    python "%PY_PATH%" %*
)

if exist "%USERPROFILE%\.dotdot" (
    set /p DOT_STYLE=<"%USERPROFILE%\.dotdot"
    if "!DOT_STYLE!"=="1" prompt $M...$G
    if "!DOT_STYLE!"=="2" prompt $P$_$G
    if "!DOT_STYLE!"=="3" prompt $G
    if "!DOT_STYLE!"=="4" prompt
)