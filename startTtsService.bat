@echo off

if "%~1"=="" (
    echo 用法: startTtsService.bat [GPU_ID] [PORT]
    echo.
    echo 示例:
    echo   startTtsService.bat 0 8000
    echo   startTtsService.bat 1 8001
    echo   startTtsService.bat 2 8002
    echo.
    echo 参数说明:
    echo   GPU ID - GPU设备ID，默认为0
    echo   PORT   - 服务端口号，默认为8000
    exit /b 1
)

set GPU_ID=%~1
set PORT=%~2

if "%GPU_ID%"=="" set GPU_ID=0
if "%PORT%"=="" set PORT=8000

echo.
echo ========================================
echo 启动单个TTS服务
echo ========================================
echo.
echo 配置:
echo   GPU ID: %GPU_ID%
echo   端口: %PORT%
echo.

set ROOT_DIR=%~dp0
set ROOT_DIR=%ROOT_DIR:~0,-1%
set LOG_DIR=%ROOT_DIR%\logs
set LOG_FILE=%LOG_DIR%\tts_gpu%GPU_ID%_port%PORT%.log

if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"

echo 设置环境变量...
set HF_HUB_DISABLE_SYMLINKS_WARNING=true
set HF_HOME=%ROOT_DIR%\checkpoints
set MODELSCOPE_CACHE=%ROOT_DIR%\checkpoints
set PATH=%ROOT_DIR%;%ROOT_DIR%\ffmpeg;%PATH%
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
set DEVICE=cuda:%GPU_ID%

echo.
echo 启动TTS服务...
echo 日志文件: %LOG_FILE%
echo.

cd /d "%ROOT_DIR%"
"%ROOT_DIR%\uv.exe" run api.py --mode api --device %DEVICE% --api-port %PORT% > "%LOG_FILE%" 2>&1

echo.
echo 服务已停止
