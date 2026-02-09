import json
import os

project_dir = r"d:\index-tts\video.project.1"
config_file = os.path.join(project_dir, "project.json")

project_config = {
    "ProjectId": "",
    "ProjectName": "",
    "VideoId": "1",
    "BaseDirectory": project_dir,
    "SourceVideoPath": os.path.join(project_dir, "source", "1_30s.mp4"),
    "SourceAudioPath": os.path.join(project_dir, "extracted_audio.wav"),
    "SourceSubtitlePath": os.path.join(project_dir, "subtitle_en_30.srt"),
    "TargetSubtitlePath": "",
    "TargetAudioSegmentsPath": "",
    "OutputVideoPath": "",
    "OutputAudioPath": "",
    "BaseAudioPath": os.path.join(project_dir, "extracted_audio.wav"),
    "SubtitlePath": os.path.join(project_dir, "subtitle_en_30.srt"),
    "SegmentsDirectory": os.path.join(project_dir, "segments"),
    "SegmentsTargetDirectory": os.path.join(project_dir, "segments", "target"),
    "OutputPath": os.path.join(project_dir, "audio_merged.wav"),
    "ProcessedDirectory": project_dir,
    "AdjustedDirectory": os.path.join(project_dir, "segments", "adjusted"),
    "SilenceDirectory": os.path.join(project_dir, "segments", "silence"),
    "TempDirectory": os.path.join(project_dir, "segments", "temp"),
    "AudioTracks": [],
    "SubtitleTracks": [],
    "ChineseAudioSegments": [],
    "AudioSegmentAdjustments": [],
    "AudioVerificationResult": None,
    "Status": "Idle",
    "KeepFiles": True,
    "TranslationLimit": 20
}

with open(config_file, 'w', encoding='utf-8') as f:
    json.dump(project_config, f, indent=2, ensure_ascii=False)

print(f"项目配置已保存到: {config_file}")
print(f"\n关键配置:")
print(f"  源视频: {project_config['SourceVideoPath']}")
print(f"  源字幕: {project_config['SourceSubtitlePath']}")
print(f"  基础目录: {project_config['BaseDirectory']}")

if os.path.exists(project_config['SourceVideoPath']):
    print(f"\n✓ 源视频文件存在")
else:
    print(f"\n✗ 源视频文件不存在")

if os.path.exists(project_config['SourceSubtitlePath']):
    print(f"✓ 源字幕文件存在")
else:
    print(f"✗ 源字幕文件不存在")
