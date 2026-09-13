# DotDot Windows PowerShell Installer
# Usage:
#   irm https://raw.githubusercontent.com/Sanskar-Awachar-commits/dotdot/main/install.ps1 | iex

$ErrorActionPreference = "Stop"

$Repo = "Sanskar-Awachar-commits/dotdot"
$InstallDir = if ($env:FETCHD_INSTALL_DIR) { 
    Join-Path $env:FETCHD_INSTALL_DIR "bin" 
} else { 
    Join-Path $env:USERPROFILE "programs\bin" 
}

if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
}

$BinaryTarget = Join-Path $InstallDir "dotdot.exe"
$Downloaded = $false

# 1. Try downloading precompiled release binary
try {
    $ReleaseUrl = "https://api.github.com/repos/$Repo/releases/latest"
    $ReleaseData = Invoke-RestMethod -Uri $ReleaseUrl -Headers @{ "User-Agent" = "dotdot-installer" } -ErrorAction Stop
    $Asset = $ReleaseData.assets | Where-Object { $_.name -like "*windows*.exe" -or $_.name -eq "dotdot.exe" } | Select-Object -First 1

    if ($Asset) {
        Invoke-WebRequest -Uri $Asset.browser_download_url -OutFile $BinaryTarget -UseBasicParsing
        $Downloaded = $true
    }
} catch {
}

# 2. Fallback: Build locally if running inside repository
if (-not $Downloaded -and (Test-Path (Join-Path $PSScriptRoot "dotdot.py"))) {
    try {
        pyinstaller --onefile --clean --name dotdot (Join-Path $PSScriptRoot "dotdot.py") | Out-Null
        $BuiltBinary = Join-Path $PSScriptRoot "dist\dotdot.exe"
        if (Test-Path $BuiltBinary) {
            Copy-Item -Path $BuiltBinary -Destination $BinaryTarget -Force
            $Downloaded = $true
        }
    } catch {
        Write-Host "[-] Build failed: $_" -ForegroundColor Red
    }
}

# Also copy alias 'dot.exe'
$DotAlias = Join-Path $InstallDir "dot.exe"
if (Test-Path $BinaryTarget) {
    Copy-Item -Path $BinaryTarget -Destination $DotAlias -Force
}

# 3. Add to User PATH if needed
$UserPath = [Environment]::GetEnvironmentVariable("PATH", "User")
$PathParts = $UserPath -split ";" | Where-Object { $_ -ne "" }

if ($PathParts -notcontains $InstallDir) {
    $NewUserPath = ($PathParts + $InstallDir) -join ";"
    [Environment]::SetEnvironmentVariable("PATH", $NewUserPath, "User")
    $env:PATH = "$env:PATH;$InstallDir"
}

# 4. Install hooks
if (Test-Path $BinaryTarget) {
    & $BinaryTarget --install
}

Write-Host "[dotdot] Installed successfully to $BinaryTarget" -ForegroundColor Green
