#!/bin/bash
# Build script for creating Windows executable from Linux
# Uses PyInstaller with Wine for cross-compilation

set -euo pipefail

echo "=========================================="
echo "Audio Extractor - Windows Build Script"
echo "=========================================="
echo ""

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "Warning: This script is designed for Linux."
    echo "For Windows, run PyInstaller directly:"
    echo "  pyinstaller --onefile --windowed audio_extractor.py"
    exit 1
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check for Python
if ! command_exists python3; then
    echo "Error: python3 is not installed"
    exit 1
fi

echo "Step 1: Installing dependencies..."
python3 -m pip install -r requirements.txt

echo ""
echo "Step 2: Building Windows executable..."
echo ""

# Option 1: If Wine is available, use it for true Windows build
if command_exists wine; then
    echo "Wine detected. Building native Windows executable..."

    # Setup Wine Python environment if not exists
    if [ ! -d "$HOME/.wine/drive_c/Python311" ]; then
        echo "Please install Python for Windows in Wine first:"
        echo "  wine msiexec /i python-3.11.x-amd64.msi"
        echo ""
        echo "Or download from: https://www.python.org/downloads/windows/"
        echo ""
        echo "Falling back to Linux-native build (can only be tested on Linux)..."
    else
        wine python -m pip install pyinstaller
        wine python -m PyInstaller \
            --onefile \
            --windowed \
            --name "AudioExtractor" \
            --clean \
            audio_extractor.py

        echo ""
        echo "Build complete! Executable: dist/AudioExtractor.exe"
        exit 0
    fi
fi

# Option 2: Build Linux version for testing (or if targeting Linux)
echo "Building Linux executable (for testing)..."
echo ""
echo "Note: To build a Windows .exe from Linux, you need either:"
echo "  1. Wine with Python for Windows installed"
echo "  2. A Windows VM or machine"
echo "  3. Use GitHub Actions (see .github/workflows/build.yml)"
echo ""

python3 -m PyInstaller \
    --onefile \
    --windowed \
    --name "AudioExtractor" \
    --clean \
    audio_extractor.py

echo ""
echo "=========================================="
echo "Build complete!"
echo "=========================================="
echo ""
echo "Executable location: dist/AudioExtractor"
echo ""
echo "To build for Windows, use one of these methods:"
echo ""
echo "1. GitHub Actions (recommended):"
echo "   - Push to GitHub with the included workflow"
echo "   - Download the built .exe from Actions artifacts"
echo ""
echo "2. Windows machine/VM:"
echo "   pip install pyinstaller"
echo "   pyinstaller --onefile --windowed audio_extractor.py"
echo ""
echo "3. Wine on Linux:"
echo "   - Install Wine"
echo "   - Install Python for Windows in Wine"
echo "   - Run this script again"
echo ""
