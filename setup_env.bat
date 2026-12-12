@echo off
setlocal

REM Check if Python 3.10 is installed via py launcher
py -3.10 --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python 3.10 is not found.
    echo Please install Python 3.10 first: https://www.python.org/downloads/release/python-31011/
    echo Make sure to check "Install launcher for all users (recommended)" during installation.
    pause
    exit /b 1
)

echo [INFO] Found Python 3.10, creating virtual environment...
py -3.10 -m venv venv

echo [INFO] Activating virtual environment...
call venv\Scripts\activate

echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

echo [INFO] Installing PaddlePaddle (CPU version for compatibility)...
python -m pip install paddlepaddle -i https://mirror.baidu.com/pypi/simple

echo [INFO] Installing PaddleOCR and other dependencies...
python -m pip install "paddleocr>=2.6.0" opencv-python numpy requests python-dotenv fastapi uvicorn python-multipart dashscope

echo [SUCCESS] Environment setup complete!
echo To run the server, use: run_server.bat
pause
