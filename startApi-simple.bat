@echo off
:: Set code page to UTF-8
chcp 65001

echo.
echo ========================================
echo Index-TTS2 API Service
echo Windows Integration Package by pvt9.com
echo ========================================
echo.
echo First run will configure environment and download dependencies
echo Using Aliyun mirror for faster downloads
echo This may take a while, please be patient
echo If download fails, close and restart
echo.

:: Environment variables
set HF_HUB_DISABLE_SYMLINKS_WARNING=true
set ROOT_DIR=%~dp0
set ROOT_DIR=%ROOT_DIR:~0,-1%
set HF_HOME=%ROOT_DIR%\checkpoints
set MODELSCOPE_CACHE=%ROOT_DIR%\checkpoints
set PATH=%ROOT_DIR%;%ROOT_DIR%\ffmpeg;%PATH%

:: Mirror settings
set UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
set UV_TRUSTED_HOST=mirrors.aliyun.com
set UV_PYPI_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
set UV_CONCURRENT_DOWNLOADS=8
set UV_MAX_RETRIES=5
set UV_HTTP_TIMEOUT=300
set HF_ENDPOINT=https://hf-mirror.com
set HUGGINGFACE_HUB_CACHE=%HF_HOME%
set TRANSFORMERS_CACHE=%HF_HOME%
set MODELSCOPE_DOMAIN=www.modelscope.cn
set MODELSCOPE_CACHE=%ROOT_DIR%\checkpoints

:: Download model
echo Downloading IndexTTS-2 model from domestic mirror...
"%ROOT_DIR%\uv.exe" run --index-url https://mirrors.aliyun.com/pypi/simple/ modelscope download --model IndexTeam/IndexTTS-2 --local_dir checkpoints

:: Start API service
echo.
echo Starting API service...
"%ROOT_DIR%\uv.exe" run api.py --mode api

echo.
echo Service stopped. Press any key to exit...
pause > nul