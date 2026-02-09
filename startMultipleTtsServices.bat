@echo off
chcp 65001 > nul

setlocal enabledelayedexpansion

if "%~1"=="" (
    echo 用法: startMultipleTtsServices.bat [服务数量] [起始端口] [GPU列表]
    echo.
    echo 示例:
    echo   startMultipleTtsServices.bat 5 8000 0,1,2,3,4
    echo   startMultipleTtsServices.bat 3 8000 0,1,2
    echo   startMultipleTtsServices.bat 5 8000
    echo.
    echo 参数说明:
    echo   服务数量   - 要启动的TTS服务数量，默认为5
    echo   起始端口   - 第一个服务的端口号，默认为8000
    echo   GPU列表    - 逗号分隔的GPU ID列表，如 0,1,2,3,4
    echo                如果不指定，则使用 0,1,2,3,4
    exit /b 1
)

set SERVICE_COUNT=%~1
set START_PORT=%~2
set GPU_LIST=%~3

if "%SERVICE_COUNT%"=="" set SERVICE_COUNT=5
if "%START_PORT%"=="" set START_PORT=8000
if "%GPU_LIST%"=="" set GPU_LIST=0,1,2,3,4

echo.
echo ========================================
echo 启动多个TTS服务
echo ========================================
echo.
echo 配置:
echo   服务数量: %SERVICE_COUNT%
echo   起始端口: %START_PORT%
echo   GPU列表: %GPU_LIST%
echo.

set ROOT_DIR=%~dp0
set ROOT_DIR=%ROOT_DIR:~0,-1%
set TEMP_DIR=%ROOT_DIR%\temp_tts_services

if not exist "%TEMP_DIR%" mkdir "%TEMP_DIR%"

for /L %%i in (0,1,%SERVICE_COUNT%) do (
    if %%i lss %SERVICE_COUNT% (
        set /a PORT=START_PORT+%%i
        
        for /f "tokens=%%i delims=," %%g in ("%GPU_LIST%") do (
            if %%i lss %SERVICE_COUNT% (
                set GPU_ID=%%g
            )
        )
        
        echo 启动服务 %%i: GPU=!GPU_ID!, 端口=!PORT!
        
        set BATCH_FILE=%TEMP_DIR%\start_tts_%%i.bat
        set LOG_FILE=%TEMP_DIR%\tts_%%i.log
        
        (
            echo @echo off
            echo chcp 65001 ^> nul
            echo set HF_HUB_DISABLE_SYMLINKS_WARNING=true
            echo set ROOT_DIR=%ROOT_DIR%
            echo set HF_HOME=%%ROOT_DIR%%\checkpoints
            echo set MODELSCOPE_CACHE=%%ROOT_DIR%%\checkpoints
            echo set PATH=%%ROOT_DIR%%;%%ROOT_DIR%%\ffmpeg;%%PATH%%
            echo set UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
            echo set UV_TRUSTED_HOST=mirrors.aliyun.com
            echo set UV_PYPI_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
            echo set UV_CONCURRENT_DOWNLOADS=8
            echo set UV_MAX_RETRIES=5
            echo set UV_HTTP_TIMEOUT=300
            echo set HF_ENDPOINT=https://hf-mirror.com
            echo set HUGGINGFACE_HUB_CACHE=%%HF_HOME%%
            echo set TRANSFORMERS_CACHE=%%HF_HOME%%
            echo set MODELSCOPE_DOMAIN=www.modelscope.cn
            echo set MODELSCOPE_CACHE=%%ROOT_DIR%%\checkpoints
            echo set DEVICE=cuda:!GPU_ID!
            echo.
            echo cd /d "%%ROOT_DIR%%"
            echo echo Starting TTS Service %%i on GPU !GPU_ID!, Port !PORT! ^>^> "!LOG_FILE!"
            echo "%%ROOT_DIR%%\uv.exe" run api.py --mode api --device %%DEVICE%% --port !PORT! ^>^> "!LOG_FILE!" 2^>^&1
        ) > "!BATCH_FILE!"
        
        start /min cmd /c "!BATCH_FILE!"
        
        echo   已启动，日志文件: !LOG_FILE!
        
        timeout /t 2 /nobreak ^>nul
    )
)

echo.
echo ========================================
echo 所有服务启动完成
echo ========================================
echo.
echo 服务列表:
for /L %%i in (0,1,%SERVICE_COUNT%) do (
    if %%i lss %SERVICE_COUNT% (
        set /a PORT=START_PORT+%%i
        echo   服务 %%i: http://127.0.0.1:!PORT!/generate
    )
)
echo.
echo 日志目录: %TEMP_DIR%
echo.
echo 使用以下命令查看日志:
echo   type %TEMP_DIR%\tts_0.log
echo.
echo 使用以下命令停止所有服务:
echo   taskkill /F /IM cmd.exe /FI "WINDOWTITLE eq start_tts_*"
echo.
pause
