#!/bin/bash
# Builds the public program-only zip from this repository. Run from anywhere. Does not upload.
# Needs Go (cross-compiles for Windows). Output: dist/Raabt.zip
set -e
cd "$(dirname "$0")"
ROOT=$PWD
VER=$(sed -n 's/^version = "\(.*\)"/\1/p' Cargo.toml | head -1)
OUT=$ROOT/dist; rm -rf "$OUT"; mkdir -p "$OUT/Raabt/LICENSES"
(cd shell && GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w -H windowsgui" -o "$OUT/Raabt/raabt.exe" .)
cp assets/raabt-icon.ico "$OUT/Raabt/"
# public licences only
for f in LICENSES/*-LICENSE.txt LICENSES/LGPL-3.0.txt; do cp "$f" "$OUT/Raabt/LICENSES/"; done
cat > "$OUT/Raabt/README.txt" <<EOT
Raabt $VER - portable offline bookmark vault for Windows
=========================================================

Run raabt.exe. There is no installer.

Requirements: Windows 10 or 11 with the Microsoft Edge WebView2 Runtime. It is already present on current Windows; if it is missing, install it free of charge from Microsoft.

Your data lives in a folder named Raabt-data next to raabt.exe: the vault, images, backups, and any fonts you add. To update, close the app, copy Raabt-data somewhere safe, and replace raabt.exe only. Do not delete Raabt-data.

To move the program, copy the whole folder. It keeps working from a USB stick.

Start with Windows, the tray icon and the global hotkey are all off until you enable them in Settings.

Fonts: Raabt bundles open-licensed fonts. Their licenses are in the LICENSES folder.
EOT
(cd "$OUT" && zip -qr Raabt.zip Raabt)
sha256sum "$OUT/Raabt/raabt.exe" "$OUT/Raabt.zip"
