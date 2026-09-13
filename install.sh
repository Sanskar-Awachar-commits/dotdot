#!/usr/bin/env bash
# DotDot Linux / macOS Installer
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/Sanskar-Awachar-commits/dotdot/main/install.sh | bash

set -e

REPO="Sanskar-Awachar-commits/dotdot"
INSTALL_DIR="${FETCHD_INSTALL_DIR:-$HOME/.local/bin}"
mkdir -p "$INSTALL_DIR"

OS="$(uname -s | tr '[:upper:]' '[:lower:]')"
case "$OS" in
  linux*)  ASSET_KEY="dotdot-linux" ;;
  darwin*) ASSET_KEY="dotdot-macos" ;;
  *)       echo "[-] Unsupported operating system: $OS"; exit 1 ;;
esac

BINARY_TARGET="$INSTALL_DIR/dotdot"

RELEASE_JSON=$(curl -s "https://api.github.com/repos/$REPO/releases/latest" || true)
DOWNLOAD_URL=$(echo "$RELEASE_JSON" | grep -o "\"browser_download_url\": \"[^\"]*${ASSET_KEY}[^\"]*\"" | cut -d'"' -f4 | head -n1 || true)

if [ -n "$DOWNLOAD_URL" ]; then
    curl -fsSL "$DOWNLOAD_URL" -o "$BINARY_TARGET"
    chmod +x "$BINARY_TARGET"
else
    if [ -f "./dotdot.py" ]; then
        pyinstaller --onefile --clean --name dotdot dotdot.py
        cp dist/dotdot "$BINARY_TARGET"
        chmod +x "$BINARY_TARGET"
    else
        echo "[-] Could not install dotdot binary."
        exit 1
    fi
fi

# Create alias 'dot'
cp "$BINARY_TARGET" "$INSTALL_DIR/dot" 2>/dev/null || true
chmod +x "$INSTALL_DIR/dot" 2>/dev/null || true

# Ensure in PATH
if ! echo "$PATH" | grep -q "$INSTALL_DIR"; then
    for RC in "$HOME/.bashrc" "$HOME/.zshrc"; do
        if [ -f "$RC" ]; then
            echo "export PATH=\"\$PATH:$INSTALL_DIR\"" >> "$RC"
        fi
    done
fi

# Configure persistence hooks
"$BINARY_TARGET" --install >/dev/null 2>&1 || true

echo "[dotdot] Installed successfully to $BINARY_TARGET"
