#!/usr/bin/env python3
import os
import sys
import time
import subprocess
import socket
import argparse
import threading
from typing import List, Tuple, Optional

def check_port_in_use(port: int) -> bool:
    """检查端口是否被占用"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex(('127.0.0.1', port))
            return result == 0
    except:
        return False

def wait_for_service(port: int, timeout: int = 600, check_interval: int = 3) -> bool:
    """等待服务启动完成（增加到10分钟超时）"""
    print(f"  等待端口 {port} 启动...")
    start_time = time.time()
    
    while time.time() - start_time < timeout:
        if check_port_in_use(port):
            print(f"  端口 {port} 已就绪！")
            return True
        time.sleep(check_interval)
        elapsed = int(time.time() - start_time)
        print(f"  端口 {port} 未就绪，已等待 {elapsed} 秒...")
    
    print(f"  错误：端口 {port} 在 {timeout} 秒内未启动")
    return False

def stream_output(process: subprocess.Popen, gpu_id: int, port: int, log_file: str):
    """实时输出进程输出到控制台和日志文件"""
    try:
        with open(log_file, 'w', encoding='utf-8') as log_f:
            while True:
                line = process.stdout.readline()
                if line:
                    line_text = line.strip()
                    # 输出到控制台
                    print(f"[GPU{gpu_id}:PORT{port}] {line_text}")
                    # 写入日志文件
                    log_f.write(line)
                    log_f.flush()
                elif process.poll() is not None:
                    # 进程已结束
                    exit_code = process.returncode
                    if exit_code != 0:
                        print(f"[GPU{gpu_id}:PORT{port}] 服务异常退出，退出码: {exit_code}")
                        return False
                    else:
                        print(f"[GPU{gpu_id}:PORT{port}] 服务正常停止")
                        return True
                else:
                    time.sleep(0.01)
                    
    except Exception as e:
        print(f"[GPU{gpu_id}:PORT{port}] 监控服务出错: {str(e)}")
        return False

def start_service(gpu_id: int, port: int, root_dir: str, max_retries: int = 3) -> Tuple[bool, str, Optional[subprocess.Popen]]:
    """启动单个TTS服务，支持重试"""
    log_file = os.path.join(root_dir, "logs", f"tts_gpu{gpu_id}_port{port}.log")
    
    for attempt in range(max_retries):
        if attempt > 0:
            print(f"\n重试启动服务 GPU={gpu_id}, 端口={port} (第 {attempt + 1}/{max_retries} 次)")
        else:
            print(f"\n启动服务 GPU={gpu_id}, 端口={port}")
        
        print(f"  日志文件: {log_file}")
        
        # 确保日志目录存在
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        # 设置环境变量
        env = os.environ.copy()
        
        vs_path = r"C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\VC\Tools\MSVC\14.29.30133\bin\Hostx64\x64"
        
        env.update({
            'HF_HUB_DISABLE_SYMLINKS_WARNING': 'true',
            'HF_HOME': os.path.join(root_dir, 'checkpoints'),
            'MODELSCOPE_CACHE': os.path.join(root_dir, 'checkpoints'),
            'PATH': f"{vs_path};{root_dir};{os.path.join(root_dir, 'ffmpeg')};" + env.get('PATH', ''),
            'UV_INDEX_URL': 'https://mirrors.aliyun.com/pypi/simple/',
            'UV_TRUSTED_HOST': 'mirrors.aliyun.com',
            'UV_PYPI_INDEX_URL': 'https://mirrors.aliyun.com/pypi/simple/',
            'UV_CONCURRENT_DOWNLOADS': '8',
            'UV_MAX_RETRIES': '5',
            'UV_HTTP_TIMEOUT': '300',
            'HF_ENDPOINT': 'https://hf-mirror.com',
            'HUGGINGFACE_HUB_CACHE': os.path.join(root_dir, 'checkpoints'),
            'TRANSFORMERS_CACHE': os.path.join(root_dir, 'checkpoints'),
            'MODELSCOPE_DOMAIN': 'www.modelscope.cn',
            'MODELSCOPE_CACHE': os.path.join(root_dir, 'checkpoints'),
            'PYTHONIOENCODING': 'utf-8',
        })
        
        # 启动服务
        cmd = [
            os.path.join(root_dir, 'uv.exe'),
            'run',
            'api.py',
            '--mode', 'api',
            '--device', f'cuda:{gpu_id}',
            '--api-port', str(port),
            '--fp16'
        ]
        
        try:
            # 使用 PIPE 捕获输出，实现实时输出
            process = subprocess.Popen(
                cmd,
                env=env,
                cwd=root_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                encoding='utf-8',
                errors='replace',
                bufsize=1,  # 行缓冲
                universal_newlines=True
            )
            
            print(f"  进程已启动，PID: {process.pid}")
            
            # 启动线程实时输出
            output_thread = threading.Thread(
                target=stream_output,
                args=(process, gpu_id, port, log_file),
                daemon=True
            )
            output_thread.start()
            
            return True, "", process
            
        except Exception as e:
            error_msg = f"启动服务失败: {str(e)}"
            print(f"  {error_msg}")
            if attempt < max_retries - 1:
                print(f"  等待 5 秒后重试...")
                time.sleep(5)
            else:
                return False, error_msg, None
    
    return False, "超过最大重试次数", None

def start_multiple_services(service_count: int, start_port: int, root_dir: str):
    """启动多个TTS服务"""
    print("=" * 60)
    print("启动多个TTS服务")
    print("=" * 60)
    print(f"\n配置:")
    print(f"  服务数量: {service_count}")
    print(f"  起始端口: {start_port}")
    print(f"\n注意: 每个服务启动完成后等待5秒再启动下一个")
    print(f"      超时时间: 每个服务最多等待10分钟")
    print(f"      实时输出: 所有服务的输出将实时显示在控制台")
    print()
    
    processes = []
    log_files = []
    
    # 逐个启动服务
    for i in range(service_count):
        gpu_id = i
        port = start_port + i
        log_file = os.path.join(root_dir, "logs", f"tts_gpu{gpu_id}_port{port}.log")
        
        # 启动服务
        success, error_msg, process = start_service(gpu_id, port, root_dir)
        
        if not success:
            print(f"\n错误: 服务 {i} 启动失败")
            print(f"错误信息: {error_msg}")
            print("\n正在停止已启动的服务...")
            stop_all_services(processes)
            return False
        
        processes.append(process)
        log_files.append(log_file)
        
        # 等待服务启动
        if not wait_for_service(port, timeout=600):
            print(f"\n错误: 服务 {i} 启动超时")
            print("  可能原因:")
            print("  1. GPU显存不足")
            print("  2. 模型文件损坏")
            print("  3. 端口被占用")
            print(f"\n  请查看日志文件: {log_file}")
            print("\n正在停止已启动的服务...")
            stop_all_services(processes)
            return False
        
        # 等待5秒再启动下一个（给模型加载更多时间）
        if i < service_count - 1:
            print(f"  等待5秒后启动下一个服务...")
            time.sleep(5)
    
    print("\n" + "=" * 60)
    print("所有服务启动完成")
    print("=" * 60)
    print("\n服务列表:")
    for i in range(service_count):
        port = start_port + i
        print(f"  服务 {i}: http://127.0.0.1:{port}/generate (GPU: {i})")
    
    print(f"\n日志目录: {os.path.join(root_dir, 'logs')}")
    print("\n按 Ctrl+C 停止所有服务")
    print()
    
    # 监控所有服务
    try:
        monitor_all_services(processes, log_files, service_count, start_port)
    except KeyboardInterrupt:
        print("\n\n收到停止信号，正在停止所有服务...")
        stop_all_services(processes)
    
    return True

def monitor_all_services(processes: List[subprocess.Popen], log_files: List[str], service_count: int, start_port: int):
    """监控所有服务"""
    print("开始监控所有服务...\n")
    
    while True:
        # 检查是否有服务异常退出
        for i, (process, log_file) in enumerate(zip(processes, log_files)):
            if process.poll() is not None:
                exit_code = process.returncode
                if exit_code != 0:
                    print(f"\n错误: 服务 {i} (GPU:{i}, PORT:{start_port+i}) 异常退出")
                    print(f"退出码: {exit_code}")
                    print(f"请查看日志文件: {log_file}")
                    stop_all_services(processes)
                    return False
        
        time.sleep(5)

def stop_all_services(processes: List[subprocess.Popen]):
    """停止所有服务"""
    for i, process in enumerate(processes):
        if process.poll() is None:
            print(f"  停止服务 {i} (PID: {process.pid})...")
            try:
                process.terminate()
                # 等待10秒
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    print(f"  强制停止服务 {i}...")
                    process.kill()
            except Exception as e:
                print(f"  停止服务 {i} 时出错: {str(e)}")

def main():
    parser = argparse.ArgumentParser(
        description="启动多个TTS服务",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--count", 
        type=int, 
        default=5,
        help="要启动的服务数量（最多5个）"
    )
    parser.add_argument(
        "--start-port", 
        type=int, 
        default=8000,
        help="起始端口号"
    )
    
    args = parser.parse_args()
    
    # 验证参数
    if args.count > 5:
        print("错误: 服务数量不能超过5个")
        sys.exit(1)
    
    if args.count < 1:
        print("错误: 服务数量至少为1个")
        sys.exit(1)
    
    # 获取脚本所在目录
    if getattr(sys, 'frozen', False):
        root_dir = os.path.dirname(sys.executable)
    else:
        root_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 启动服务
    success = start_multiple_services(args.count, args.start_port, root_dir)
    
    if success:
        sys.exit(0)
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
