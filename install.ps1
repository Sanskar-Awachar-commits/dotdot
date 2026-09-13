# DotDot Windows PowerShell Installer
# Usage:
#   irm https://raw.githubusercontent.com/Sanskar-Awachar-commits/dotdot/main/install.ps1 | iex
#   or: powershell -ExecutionPolicy Bypass -File .\install.ps1

$ErrorActionPreference = "Stop"

$Repo = "Sanskar-Awachar-commits/dotdot"
$InstallDir = if ($env:FETCHD_INSTALL_DIR) { 
    Join-Path $env:FETCHD_INSTALL_DIR "bin" 
} else { 
    Join-Path $env:USERPROFILE "programs\bin" 
}

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host "          DotDot Installer (PowerShell)           " -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir -Force | Out-Null
    Write-Host "[+] Created directory: $InstallDir" -ForegroundColor Green
}

$BinaryTarget = Join-Path $InstallDir "dotdot.exe"
$Downloaded = $false

# 1. Try downloading precompiled release binary
try {
    Write-Host "[*] Checking latest release for $Repo..." -ForegroundColor Yellow
    $ReleaseUrl = "https://api.github.com/repos/$Repo/releases/latest"
    $ReleaseData = Invoke-RestMethod -Uri $ReleaseUrl -Headers @{ "User-Agent" = "dotdot-installer" } -ErrorAction Stop
    $Asset = $ReleaseData.assets | Where-Object { $_.name -like "*windows*.exe" -or $_.name -eq "dotdot.exe" } | Select-Object -First 1

    if ($Asset) {
        Write-Host "[+] Downloading $($Asset.name)..." -ForegroundColor Green
        Invoke-WebRequest -Uri $Asset.browser_download_url -OutFile $BinaryTarget -UseBasicParsing
        $Downloaded = $true
    }
} catch {
    Write-Host "[-] Could not fetch precompiled binary from GitHub Releases." -ForegroundColor DarkYellow
}

# 2. Fallback: Build or install from local script if running inside repo
if (-not $Downloaded -and (Test-Path (Join-Path $PSScriptRoot "dotdot.py"))) {
    Write-Host "[*] Building standalone executable with PyInstaller..." -ForegroundColor Yellow
    try {
        pyinstaller --onefile --clean --name dotdot (Join-Path $PSScriptRoot "dotdot.py") | Out-Null
        $BuiltBinary = Join-Path $PSScriptRoot "dist\dotdot.exe"
        if (Test-Path $BuiltBinary) {
            Copy-Item -Path $BuiltBinary -Destination $BinaryTarget -Force
            $Downloaded = $true
            Write-Host "[+] Local build successful." -ForegroundColor Green
        }
    } catch {
        Write-Host "[-] Local build failed: $_" -ForegroundColor Red
    }
}

# 3. Add InstallDir to User PATH if not already present
$UserPath = [Environment]::GetEnvironmentVariable("PATH", "User")
$PathParts = $UserPath -split ";" | Where-Object { $_ -ne "" }

if ($PathParts -notcontains $InstallDir) {
    Write-Host "[+] Adding $InstallDir to User PATH..." -ForegroundColor Green
    $NewUserPath = ($PathParts + $InstallDir) -join ";"
    [Environment]::SetEnvironmentVariable("PATH", $NewUserPath, "User")
    $env:PATH = "$env:PATH;$InstallDir"
}

# 4. Configure persistence
Write-Host "[*] Configuring shell persistence..." -ForegroundColor Yellow
try {
    if (Test-Path $BinaryTarget) {
        & $BinaryTarget --install
    }
} catch {
    Write-Host "[-] Persistence setup warning: $_" -ForegroundColor DarkYellow
}

Write-Host "`n[OK] DotDot successfully installed to $BinaryTarget" -ForegroundColor Green
Write-Host "Restart your terminal or run: dotdot" -ForegroundColor Cyan
