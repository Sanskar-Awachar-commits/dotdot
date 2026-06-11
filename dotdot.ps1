python "$PSScriptRoot\dotdot.py"
if (Test-Path .\temp_prompt.ps1) {
    . .\temp_prompt.ps1
    Remove-Item .\temp_prompt.ps1
}