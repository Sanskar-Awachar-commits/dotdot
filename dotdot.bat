@echo off
python "%~dp0dotdot.py"
if exist temp_prompt.bat (
    call temp_prompt.bat
)