@echo off
:: 强制设置UTF-8编码
chcp 65001 > nul

:: 设置控制台代码页
reg add "HKCU\Console" /v "CodePage" /t REG_DWORD /d 65001 /f > nul 2>&1
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Nls\CodePage" /v "ACP" /t REG_SZ /d 65001 /f > nul 2>&1
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Nls\CodePage" /v "OEMCP" /t REG_SZ /d 65001 /f > nul 2>&1

echo.
echo 正在启动 Index-TTS2 API服务...
echo 编码已设置为UTF-8，确保中文字符正确显示
echo.

:: 设置环境变量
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

:: 使用国内镜像下载模型
echo 正在使用国内镜像下载模型，请耐心等待...
"%ROOT_DIR%\uv.exe" run --index-url https://mirrors.aliyun.com/pypi/simple/ modelscope download --model IndexTeam/IndexTTS-2 --local_dir checkpoints

"%ROOT_DIR%\uv.exe" run api.py --mode api

pause