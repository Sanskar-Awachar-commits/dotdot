[CmdletBinding()]
param(
    [Parameter(Position=0, ValueFromRemainingArguments=$true)]
    [string[]]$Arguments
)

if ($Arguments -and $Arguments[0] -eq "--load") {
    if ($env:PS_PROMPT_STYLE) {
        if ($env:PS_PROMPT_STYLE -eq "1") { function global:prompt { "$((Get-Location | Select-Object -ExpandProperty Drive).Name):\...\$((Split-Path (Get-Location) -Leaf))> " } }
        elseif ($env:PS_PROMPT_STYLE -eq "2") { function global:prompt { "PS $($(Get-Location).Path)`n> " } }
        elseif ($env:PS_PROMPT_STYLE -eq "3") { function global:prompt { "> " } }
        elseif ($env:PS_PROMPT_STYLE -eq "4") { function global:prompt { "PS $($executionContext.SessionState.Path.CurrentLocation)> " } }
    }
    return
}

$exePath = Join-Path $PSScriptRoot "dotdot.exe"
$pyPath = Join-Path $PSScriptRoot "dotdot.py"

if (Test-Path $exePath) {
    & $exePath @Arguments
} else {
    python $pyPath @Arguments
}

if (Test-Path .\temp_prompt.ps1) {
    . .\temp_prompt.ps1
    Remove-Item .\temp_prompt.ps1 -Force -ErrorAction SilentlyContinue
}