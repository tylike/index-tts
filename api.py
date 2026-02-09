import json
import os
import sys
import threading
import time
import argparse
import tempfile
import shutil
from typing import List, Optional

import torch
from fastapi import FastAPI, File, UploadFile, HTTPException, Query, Form
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# 设置stdout编码为UTF-8，避免打印特殊字符时出错
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Import from existing codebase
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from indextts.infer_v2 import IndexTTS2

# Parse command line arguments
parser = argparse.ArgumentParser(
    description="IndexTTS2 - Text-to-Speech with API and WebUI support",
    formatter_class=argparse.ArgumentDefaultsHelpFormatter,
)
parser.add_argument("--verbose", action="store_true", default=False, help="Enable verbose mode")
parser.add_argument("--port", type=int, default=7860, help="Port to run the web UI on")
parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to run the web UI on")
parser.add_argument("--api-port", type=int, default=8000, help="Port to run the API server on")
parser.add_argument("--api-host", type=str, default="0.0.0.0", help="Host to run the API server on")
parser.add_argument("--model_dir", type=str, default="./checkpoints", help="Model checkpoints directory")
parser.add_argument("--fp16", action="store_true", default=False, help="Use FP16 for inference if available")
parser.add_argument("--use_deepspeed", action="store_true", default=False, help="Use Deepspeed to accelerate if available")
parser.add_argument("--cuda_kernel", action="store_true", default=False, help="Use cuda kernel for inference if available")
parser.add_argument("--device", type=str, default=None, help="Device to use (e.g., 'cuda:0', 'cuda:1', 'cpu'). If None, auto-detect")
parser.add_argument("--gui_seg_tokens", type=int, default=120, help="GUI: Max tokens per generation segment")
parser.add_argument("--mode", type=str, default="both", choices=["api", "webui", "both"], 
                    help="Service mode: api, webui, or both")

cmd_args = parser.parse_args()

# Validate model directory
def check_model_files():
    if not os.path.exists(cmd_args.model_dir):
        print(f"Model directory {cmd_args.model_dir} does not exist. Please download model first.")
        return False
    
    required_files = [
        "bpe.model",
        "gpt.pth",
        "config.yaml",
        "s2mel.pth",
        "wav2vec2bert_stats.pt"
    ]
    
    for file in required_files:
        file_path = os.path.join(cmd_args.model_dir, file)
        if not os.path.exists(file_path):
            print(f"Required file {file} does not exist. Please download it.")
            return False
    
    return True

if not check_model_files():
    # Try to download model if files are missing
    try:
        from modelscope.hub.snapshot_download import snapshot_download
        print(f'\n开始从 modelscope.cn 下载模型\n')
        snapshot_download(model_id='IndexTeam/IndexTTS-2', local_dir='checkpoints')
        print(f'模型下载完毕====准备启动服务')
    except Exception as e:
        print(f"Failed to download model: {e}")
        sys.exit(1)

# Initialize TTS instance
tts = IndexTTS2(
    model_dir=cmd_args.model_dir,
    cfg_path=os.path.join(cmd_args.model_dir, "config.yaml"),
    use_fp16=cmd_args.fp16,
use_deepspeed=cmd_args.use_deepspeed,
use_cuda_kernel=cmd_args.cuda_kernel,
device=cmd_args.device
)

def get_gpu_id():
    if cmd_args.device and cmd_args.device.startswith('cuda:'):
        return cmd_args.device.split(':')[1]
    return "cpu"

gpu_id = get_gpu_id()

# Create FastAPI app
app = FastAPI(
    title="IndexTTS API",
    description="IndexTTS Text-to-Speech API",
    version=tts.model_version or "1.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for testing, restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API endpoints
@app.get("/")
async def root():
    return {
        "message": "IndexTTS API is running",
        "version": tts.model_version or "1.0",
        "endpoints": {
            "generate": "/generate",
            "docs": "/docs"
        }
    }

@app.post("/generate")
async def generate_speech(
    text: str = Form(...),
    spk_audio: UploadFile = File(None),
    emo_audio: UploadFile = File(None),
    emo_mode: int = Form(0),
    emo_vector: str = Form(None),
    emo_weight: float = Form(0.0),
    num_beams: int = Form(1),
    repetition_penalty: float = Form(1.0),
    length_penalty: float = Form(1.0),
    max_mel_tokens: int = Form(8192)
):
    print("="*80)
    print(f"收到TTS请求: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"文本: {text}")
    print(f"音色音频: {spk_audio.filename if spk_audio else 'None'}")
    print(f"情感音频: {emo_audio.filename if emo_audio else 'None'}")
    print(f"情感模式: {emo_mode}")
    print(f"情感向量: {emo_vector}")
    print(f"情感权重: {emo_weight}")
    print(f"num_beams: {num_beams}")
    print(f"repetition_penalty: {repetition_penalty}")
    print(f"length_penalty: {length_penalty}")
    print(f"max_mel_tokens: {max_mel_tokens}")
    print("-"*80)
    
    # 使用临时文件管理器，确保文件在使用完毕后才删除
    temp_files = []
    
    try:
        print("步骤1: 创建临时目录")
        temp_dir = "temp_api_files"
        os.makedirs(temp_dir, exist_ok=True)
        print(f"临时目录: {temp_dir}")
        
        print("步骤2: 保存音色参考音频")
        # 使用tempfile.NamedTemporaryFile创建临时文件，确保文件句柄关闭后才删除
        spk_temp = tempfile.NamedTemporaryFile(
            dir=temp_dir,
            prefix="spk_",
            suffix=".wav",
            delete=False  # 手动控制删除时机
        )
        temp_files.append(spk_temp.name)
        spk_temp.write(await spk_audio.read())
        spk_temp.close()
        spk_audio_path = spk_temp.name
        print(f"音色音频已保存: {spk_audio_path}")
        
        emo_audio_path = None
        vec = None
        use_emo_text = False
        use_random = False
        emo_alpha = 0.0
        
        if emo_mode == 0:
            print("步骤3: emo_mode=0 - 使用音色参考音频的情感，忽略所有情感参数")
            emo_audio_path = None
            vec = None
            use_emo_text = False
            use_random = False
            emo_alpha = 0.0
        elif emo_mode == 1:
            print("步骤3: emo_mode=1 - 使用情感参考音频")
            if not emo_audio:
                raise HTTPException(status_code=400, detail="emo_audio is required when emo_mode=1")
            emo_temp = tempfile.NamedTemporaryFile(
                dir=temp_dir,
                prefix="emo_",
                suffix=".wav",
                delete=False
            )
            temp_files.append(emo_temp.name)
            emo_temp.write(await emo_audio.read())
            emo_temp.close()
            emo_audio_path = emo_temp.name
            print(f"情感音频已保存: {emo_audio_path}")
            emo_alpha = emo_weight
            vec = None
            use_emo_text = False
            use_random = False
        elif emo_mode == 2:
            print("步骤3: emo_mode=2 - 使用情感向量控制")
            if not emo_vector:
                raise HTTPException(status_code=400, detail="emo_vector is required when emo_mode=2")
            try:
                vec = json.loads(emo_vector)
                if not isinstance(vec, list) or len(vec) != 8:
                    raise ValueError("emo_vector must be a list of 8 floats")
                vec = [float(v) for v in vec]
                if sum(vec) > 1.5:
                    raise ValueError("Sum of emo_vector values must be <=1.5")
                print(f"情感向量解析成功: {vec}, sum={sum(vec)}")
            except ValueError as e:
                raise HTTPException(status_code=400, detail=str(e))
            emo_alpha = emo_weight
            use_emo_text = False
            use_random = False
        else:
            print("步骤3: emo_mode=3 - 使用随机情感")
            emo_alpha = emo_weight
            vec = None
            use_emo_text = False
            use_random = True
        
        print("步骤4: TTS 推理")
        print(f"参数: spk={spk_audio_path}, emo={emo_audio_path}, vec={vec}, emo_alpha={emo_alpha}")
        print(f"      use_emo_text={use_emo_text}, use_random={use_random}")

        output_filename = f"tts_{gpu_id}_{int(time.time() * 1000)}.wav"
        output_path = os.path.join(temp_dir, output_filename)
        
        print("步骤5: 调用TTS推理")
        result = tts.infer(
            spk_audio_prompt=spk_audio_path,
            text=text,
            output_path=output_path,
            emo_audio_prompt=emo_audio_path,
            emo_alpha=emo_alpha,
            emo_vector=vec,
            use_emo_text=use_emo_text,
            use_random=use_random,
            verbose=False,
            num_beams=num_beams,
            repetition_penalty=repetition_penalty,
            length_penalty=length_penalty,
            max_text_tokens_per_segment=max_mel_tokens
        )
        
        print(f"步骤6: TTS 推理完成")
        print(f"生成结果: {result}")

        print("步骤7: 验证输出文件")
        if not os.path.exists(result):
            raise HTTPException(status_code=500, detail=f"Output file not found: {result}")

        file_size = os.path.getsize(result)
        print(f"文件大小: {file_size} bytes")

        if file_size == 0:
            raise HTTPException(status_code=500, detail=f"Output file is empty: {result}")

        print("步骤8: 清理临时文件")
        for temp_file in temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
                    print(f"已删除: {temp_file}")
            except Exception as e:
                print(f"删除临时文件失败 {temp_file}: {str(e)}")

        print("步骤9: 返回音频文件")
        print(f"返回文件: {result}")
        print("="*80 + "\n")
        return FileResponse(
            result,
            media_type="audio/wav",
            filename=os.path.basename(result)
        )
        
    except HTTPException:
        # 清理临时文件
        for temp_file in temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except:
                pass
        raise
    except Exception as e:
        import traceback
        # 打印详细的错误堆栈
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {str(e)}")
        print(f"错误堆栈:")
        traceback.print_exc()
        
        # 清理临时文件
        for temp_file in temp_files:
            try:
                if os.path.exists(temp_file):
                    os.remove(temp_file)
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Error generating speech: {str(e)}")

# Function to start WebUI
def start_webui():
    """启动WebUI服务"""
    import gradio as gr
    from webui import demo
    demo.queue(20)
    demo.launch(server_name=cmd_args.host, server_port=cmd_args.port)

# Function to start API service
def start_api():
    """启动API服务"""
    uvicorn.run(
        "__main__:app",
        host=cmd_args.api_host,
        port=cmd_args.api_port,
        log_level="info",
        reload=False
    )

if __name__ == "__main__":
    if cmd_args.mode in ["api", "both"]:
        print(f"Starting API server on {cmd_args.api_host}:{cmd_args.api_port}")
        start_api()
    
    if cmd_args.mode in ["webui", "both"]:
        print(f"Starting WebUI on {cmd_args.host}:{cmd_args.port}")
        start_webui()
