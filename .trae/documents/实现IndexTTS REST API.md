# IndexTTS REST API 实现计划

## 1. 接口设计

### 1.1 接口列表

| 接口路径 | 方法 | 功能描述 |
|---------|------|---------|
| `/` | GET | API状态检查 |
| `/generate` | POST | 核心语音生成功能 |
| `/info` | GET | 获取模型信息 |

### 1.2 核心接口详情

#### POST `/generate`
**功能**: 生成语音，支持多种情感控制方式

**请求参数**:

| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| `text` | string | 是 | 要生成语音的文本内容 |
| `spk_audio` | file | 是 | 音色参考音频文件 |
| `emo_mode` | integer | 否 | 情感控制模式：0-与音色相同，1-使用情感参考音频，2-使用情感向量，3-使用情感文本 |
| `emo_audio` | file | 否 | 情感参考音频文件（仅当emo_mode=1时需要） |
| `emo_weight` | float | 否 | 情感权重（仅当emo_mode=1时有效，默认0.8，范围0.0-1.6） |
| `emo_vector` | list[float] | 否 | 情感向量（仅当emo_mode=2时需要，长度为8的浮点数列表，每个元素范围0.0-1.4）<br>顺序：[高兴, 愤怒, 悲伤, 恐惧, 反感, 低落, 惊讶, 平静] |
| `emo_text` | string | 否 | 情感描述文本（仅当emo_mode=3时需要） |
| `emo_random` | boolean | 否 | 是否使用情感随机采样（默认false） |
| `max_text_tokens` | integer | 否 | 每段最大文本token数（默认120） |
| `do_sample` | boolean | 否 | 是否进行采样（默认true） |
| `top_p` | float | 否 | top_p采样参数（默认0.8，范围0.0-1.0） |
| `top_k` | integer | 否 | top_k采样参数（默认30，范围0-100） |
| `temperature` | float | 否 | 温度参数（默认0.8，范围0.1-2.0） |
| `num_beams` | integer | 否 |  beam搜索数量（默认3，范围1-10） |
| `repetition_penalty` | float | 否 | 重复惩罚（默认10.0，范围0.1-20.0） |
| `length_penalty` | float | 否 | 长度惩罚（默认0.0，范围-2.0-2.0） |
| `max_mel_tokens` | integer | 否 | 最大mel token数（默认1500） |

**响应**:
- 成功: 返回生成的音频文件（二进制数据，Content-Type: audio/wav）
- 失败: 返回JSON格式错误信息

#### GET `/info`
**功能**: 获取模型信息和API状态

**响应**:
```json
{
  "status": "ok",
  "model_version": "1.0",
  "supported_languages": ["zh_CN", "en_US"],
  "emo_modes": [
    {"id": 0, "name": "与音色参考音频相同"},
    {"id": 1, "name": "使用情感参考音频"},
    {"id": 2, "name": "使用情感向量控制"},
    {"id": 3, "name": "使用情感描述文本控制"}
  ],
  "emo_vector_info": {
    "length": 8,
    "dimensions": [
      {"index": 0, "name": "高兴", "en_name": "happy", "range": [0.0, 1.4]},
      {"index": 1, "name": "愤怒", "en_name": "angry", "range": [0.0, 1.4]},
      {"index": 2, "name": "悲伤", "en_name": "sad", "range": [0.0, 1.4]},
      {"index": 3, "name": "恐惧", "en_name": "afraid", "range": [0.0, 1.4]},
      {"index": 4, "name": "反感", "en_name": "disgusted", "range": [0.0, 1.4]},
      {"index": 5, "name": "低落", "en_name": "melancholic", "range": [0.0, 1.4]},
      {"index": 6, "name": "惊讶", "en_name": "surprised", "range": [0.0, 1.4]},
      {"index": 7, "name": "平静", "en_name": "calm", "range": [0.0, 1.4]}
    ],
    "sum_limit": 1.5
  }
}
```

## 2. 实现步骤

### 2.1 创建API文件
- 创建 `api.py` 文件作为API服务入口
- 复制webui.py中的命令行参数解析逻辑
- 添加API专用参数（--api-port, --mode等）

### 2.2 实现API核心逻辑
- 初始化FastAPI应用
- 实现IndexTTS2实例共享
- 实现文件上传和处理逻辑
- 实现语音生成接口

### 2.3 集成服务启动
- 支持单独启动API服务
- 支持单独启动WebUI服务
- 支持同时启动两者

### 2.4 添加依赖
在requirements.txt中添加：
- fastapi
- uvicorn
- python-multipart

## 3. 部署和测试

### 3.1 启动方式
```bash
# 仅启动API服务
python api.py --mode api --api-port 8000

# 仅启动WebUI服务  
python api.py --mode webui --port 7860

# 同时启动API和WebUI服务
python api.py --mode both --port 7860 --api-port 8000
```

### 3.2 API文档
- 自动生成Swagger UI：访问 `http://localhost:8000/docs`
- 支持交互式测试

## 4. 技术特点

- **异步处理**: 使用FastAPI异步特性提高并发能力
- **类型安全**: 使用Python类型提示确保API参数正确性
- **自动文档**: 自动生成Swagger UI和ReDoc文档
- **文件处理**: 支持音频文件上传和下载
- **错误处理**: 完善的错误处理机制，返回清晰的错误信息
- **与WebUI共存**: 支持同时运行API和WebUI服务