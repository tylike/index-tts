@echo off
:: 将当前代码页设置为UTF-8，以正确显示中文字符。
chcp 65001 > nul

TITLE Index-TTS2 Windows整合包  pvt9.com 制作

echo.
echo 第一次启动时将配置环境、下载依赖、下载indextts2模型---
echo.
echo 已配置使用阿里云镜像源，下载速度应该会有所提升---
echo.
echo 用时会较久，请耐心等待---
echo.
echo 如果下载失败，请关闭本窗口，重新打开---
echo.


set HF_HUB_DISABLE_SYMLINKS_WARNING=true
set ROOT_DIR=%~dp0
set ROOT_DIR=%ROOT_DIR:~0,-1%
set HF_HOME=%ROOT_DIR%\checkpoints
set MODELSCOPE_CACHE=%ROOT_DIR%\checkpoints
set PATH=%ROOT_DIR%;%ROOT_DIR%\ffmpeg;%PATH%

:: 设置国内镜像源
set UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
set UV_TRUSTED_HOST=mirrors.aliyun.com
set UV_PYPI_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
set UV_CONCURRENT_DOWNLOADS=8
set UV_MAX_RETRIES=5
set UV_HTTP_TIMEOUT=300

:: 设置Hugging Face镜像源
set HF_ENDPOINT=https://hf-mirror.com
set HUGGINGFACE_HUB_CACHE=%HF_HOME%
set TRANSFORMERS_CACHE=%HF_HOME%

:: 设置ModelScope国内镜像源
set MODELSCOPE_DOMAIN=www.modelscope.cn
set MODELSCOPE_CACHE=%ROOT_DIR%\checkpoints

:: 设置GPU设备（可修改为 cuda:0, cuda:1, cpu 等）
set DEVICE=cuda:1

:: 检查模型文件是否存在，避免重复下载
set MODEL_EXISTS=1
if not exist "%ROOT_DIR%\checkpoints\bpe.model" set MODEL_EXISTS=0
if not exist "%ROOT_DIR%\checkpoints\gpt.pth" set MODEL_EXISTS=0
if not exist "%ROOT_DIR%\checkpoints\config.yaml" set MODEL_EXISTS=0
if not exist "%ROOT_DIR%\checkpoints\s2mel.pth" set MODEL_EXISTS=0
if not exist "%ROOT_DIR%\checkpoints\wav2vec2bert_stats.pt" set MODEL_EXISTS=0

if %MODEL_EXISTS%==1 (
    echo 模型文件已存在，跳过下载...
) else (
    echo 正在使用国内镜像下载模型，请耐心等待...
    call "%ROOT_DIR%\uv.exe" run --index-url https://mirrors.aliyun.com/pypi/simple/ modelscope download --model IndexTeam/IndexTTS-2 --local_dir checkpoints
)


call "%ROOT_DIR%\uv.exe" run webui.py --device %DEVICE%

pause