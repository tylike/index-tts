# 启动TTS服务脚本
param(
    [int]$GPU_ID = 0,
    [int]$PORT = 8000
)

Write-Host "启动TTS服务 - GPU: $GPU_ID, 端口: $PORT" -ForegroundColor Green

$env:HF_HUB_DISABLE_SYMLINKS_WARNING = "true"
$env:HF_HOME = "d:\index-tts\checkpoints"
$env:MODELSCOPE_CACHE = "d:\index-tts\checkpoints"
$env:PATH = "d:\index-tts;d:\index-tts\ffmpeg;$env:PATH"
$env:UV_INDEX_URL = "https://mirrors.aliyun.com/pypi/simple/"
$env:UV_TRUSTED_HOST = "mirrors.aliyun.com"
$env:UV_PYPI_INDEX_URL = "https://mirrors.aliyun.com/pypi/simple/"
$env:UV_CONCURRENT_DOWNLOADS = "8"
$env:UV_MAX_RETRIES = "5"
$env:UV_HTTP_TIMEOUT = "300"
$env:HF_ENDPOINT = "https://hf-mirror.com"
$env:HUGGINGFACE_HUB_CACHE = "d:\index-tts\checkpoints"
$env:TRANSFORMERS_CACHE = "d:\index-tts\checkpoints"
$env:MODELSCOPE_DOMAIN = "www.modelscope.cn"
$env:MODELSCOPE_CACHE = "d:\index-tts\checkpoints"
$env:DEVICE = "cuda:$GPU_ID"

Set-Location "d:\index-tts"

$LOG_FILE = "d:\index-tts\logs\tts_gpu${GPU_ID}_port${PORT}.log"
$LOG_DIR = "d:\index-tts\logs"

if (-not (Test-Path $LOG_DIR)) {
    New-Item -ItemType Directory -Path $LOG_DIR -Force | Out-Null
}

Write-Host "日志文件: $LOG_FILE" -ForegroundColor Cyan

& .\uv.exe run api.py --mode api --device cuda:$GPU_ID --api-port $PORT 2>&1 | Tee-Object -FilePath $LOG_FILE
