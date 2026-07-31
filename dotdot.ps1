param([string]$Action)

if ($Action -eq "--load") {
    if ($env:PS_PROMPT_STYLE) {
        if ($env:PS_PROMPT_STYLE -eq "1") { function global:prompt { "$(Get-Location | Select-Object -ExpandProperty Drive):\...\$((Split-Path (Get-Location) -Leaf))> " } }
        if ($env:PS_PROMPT_STYLE -eq "2") { function global:prompt { "PS $($(Get-Location).Path)`n> " } }
        if ($env:PS_PROMPT_STYLE -eq "3") { function global:prompt { "> " } }
        if ($env:PS_PROMPT_STYLE -eq "4") { function global:prompt { "PS $($executionContext.SessionState.Path.CurrentLocation)> " } }
    }
    exit
}

python "$PSScriptRoot\dotdot.py"
if (Test-Path .\temp_prompt.ps1) {
    . .\temp_prompt.ps1
    Remove-Item .\temp_prompt.ps1
}