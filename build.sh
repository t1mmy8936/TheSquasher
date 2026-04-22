#!/usr/bin/env bash
# build.sh — Build THE SQUASHER into a standalone executable using PyInstaller.
# Output: dist/TheSquasher  (macOS/Linux)  or  dist/TheSquasher.exe  (Windows)

set -e

echo "Checking for PyInstaller..."
if ! python3 -m PyInstaller --version &>/dev/null; then
    echo "PyInstaller not found. Installing..."
    pip3 install pyinstaller
fi

echo "Building THE SQUASHER GUI executable..."
python3 -m PyInstaller \
    --onefile \
    --windowed \
    --name TheSquasher \
    --strip \
    squasher.py

echo ""
echo "Done! Executable is at:  dist/TheSquasher"
echo ""
echo "Run it with:  open dist/TheSquasher   (macOS)"
echo "          or:  ./dist/TheSquasher"
