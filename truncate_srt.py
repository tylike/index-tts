srt_path = r"d:\index-tts\video.project.1\subtitle_en.srt"
output_path = r"d:\index-tts\video.project.1\subtitle_en_30.srt"

with open(srt_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"总行数: {len(lines)}")

count = 0
output_lines = []
i = 0
while i < len(lines) and count < 30:
    line = lines[i]
    
    if line.strip().isdigit():
        count += 1
        print(f"找到第 {count} 条字幕")
    
    output_lines.append(line)
    i += 1

print(f"\n总共提取了 {count} 条字幕")
print(f"输出行数: {len(output_lines)}")

with open(output_path, 'w', encoding='utf-8') as f:
    f.writelines(output_lines)

print(f"\n前30条字幕已保存到: {output_path}")
