[CmdletBinding()]
param(
    [Parameter(Position=0, ValueFromRemainingArguments=$true)]
    [string[]]$Arguments
)

$exePath = Join-Path $PSScriptRoot "dotdot.exe"
$pyPath = Join-Path $PSScriptRoot "dotdot.py"

if (Test-Path $exePath) {
    & $exePath @Arguments
} elseif (Test-Path $pyPath) {
    python $pyPath @Arguments
} else {
    Write-Error "dotdot executable or python script not found."
}