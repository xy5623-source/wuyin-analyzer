@echo off
setlocal
echo ============================================
echo  Five-Tone Music Analyzer - Setup
echo ============================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10+ and check "Add to PATH".
    pause
    exit /b 1
)
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo [ERROR] Python 3.10+ is required. Found:
    python --version
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo [ERROR] Failed to create venv.
    pause
    exit /b 1
)
call venv\Scripts\activate.bat

echo [2/4] Installing PyTorch (CPU)...
python -m pip install --upgrade pip
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
if errorlevel 1 (
    echo [ERROR] PyTorch install failed. Check network.
    pause
    exit /b 1
)

echo [3/4] Installing other dependencies...
pip install librosa matplotlib pillow numpy
if errorlevel 1 (
    echo [ERROR] Dependency install failed. Check network.
    pause
    exit /b 1
)

echo [4/4] Downloading CNPM model (~339MB)...
python download_models.py
if errorlevel 1 (
    echo [WARN] Model download failed. If HuggingFace is blocked, set a proxy then retry:
    echo        set HTTPS_PROXY=http://127.0.0.1:7890
    echo        venv\Scripts\python.exe download_models.py
    echo     Or manually put save_vgg11bn.pt into the models\ folder.
)
if not exist models\save_vgg11bn.pt (
    echo [WARN] models\save_vgg11bn.pt is still missing - analysis will fail until it is there.
)

echo.
echo ============================================
echo  Done! Usage:
echo    venv\Scripts\python.exe cnpm_batch.py "MUSIC_DIR" --out result.csv
echo    venv\Scripts\python.exe segment.py "MUSIC_DIR" --windows 3
echo    venv\Scripts\python.exe guijing.py --csv result.csv
echo ============================================
pause
