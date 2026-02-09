import json
import re

project_file = r"d:\index-tts\VideoTranslate\bin\Debug\net8.0\TestProject5_updated.json"

with open(project_file, 'r', encoding='utf-8') as f:
    project = json.load(f)

print(f"原始 SourceVideoPath: {project.get('SourceVideoPath')}")

project['SourceVideoPath'] = r"d:\index-tts\video.project.1\source\1_30s.mp4"

print(f"新的 SourceVideoPath: {project.get('SourceVideoPath')}")

with open(project_file, 'w', encoding='utf-8') as f:
    json.dump(project, f, indent=2, ensure_ascii=False)

print(f"\n项目文件已更新: {project_file}")
