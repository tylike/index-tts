@echo off
:: Force UTF-8 encoding for this session
chcp 65001 > nul

echo.
echo Starting Index-TTS2 API Service...
echo Encoding set to UTF-8 for proper Chinese character display
echo.

:: Set environment variables
set HF_HUB_DISABLE_SYMLINKS_WARNING=true
set ROOT_DIR=%~dp0
set ROOT_DIR=%ROOT_DIR:~0,-1%
set HF_HOME=%ROOT_DIR%\checkpoints
set MODELSCOPE_CACHE=%ROOT_DIR%\checkpoints
set PATH=%ROOT_DIR%;%ROOT_DIR%\ffmpeg;%PATH%

:: Set domestic mirror sources
set UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
set UV_TRUSTED_HOST=mirrors.aliyun.com
set UV_PYPI_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
set UV_CONCURRENT_DOWNLOADS=8
set UV_MAX_RETRIES=5
set UV_HTTP_TIMEOUT=300

:: Set Hugging Face mirror
set HF_ENDPOINT=https://hf-mirror.com
set HUGGINGFACE_HUB_CACHE=%HF_HOME%
set TRANSFORMERS_CACHE=%HF_HOME%

:: Set ModelScope mirror
set MODELSCOPE_DOMAIN=www.modelscope.cn
set MODELSCOPE_CACHE=%ROOT_DIR%\checkpoints

:: Set GPU device (can be changed to cuda:0, cuda:1, cpu, etc.)
set DEVICE=cuda:1

:: Check if model files exist before downloading
set MODEL_EXISTS=1
if not exist "%ROOT_DIR%\checkpoints\bpe.model" set MODEL_EXISTS=0
if not exist "%ROOT_DIR%\checkpoints\gpt.pth" set MODEL_EXISTS=0
if not exist "%ROOT_DIR%\checkpoints\config.yaml" set MODEL_EXISTS=0
if not exist "%ROOT_DIR%\checkpoints\s2mel.pth" set MODEL_EXISTS=0
if not exist "%ROOT_DIR%\checkpoints\wav2vec2bert_stats.pt" set MODEL_EXISTS=0

if %MODEL_EXISTS%==1 (
    echo Model files already exist, skipping download...
) else (
    echo Downloading model using domestic mirror, please wait...
    "%ROOT_DIR%\uv.exe" run --index-url https://mirrors.aliyun.com/pypi/simple/ modelscope download --model IndexTeam/IndexTTS-2 --local_dir checkpoints
)

:: Start API
"%ROOT_DIR%\uv.exe" run api.py --mode api --device %DEVICE%

pause