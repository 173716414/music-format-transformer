#!/usr/bin/env python3
"""
FLAC文件分析工具
分析音频文件的采样率、位深度、声道数等参数
"""

import os
import subprocess
import json
import sys
from pathlib import Path

def get_audio_info(file_path):
    """获取音频文件的详细信息"""
    try:
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', '-show_streams', file_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            return None
            
        data = json.loads(result.stdout)
        
        # 查找音频流
        audio_stream = None
        for stream in data.get('streams', []):
            if stream.get('codec_type') == 'audio':
                audio_stream = stream
                break
                
        if not audio_stream:
            return None
            
        return {
            'file_path': file_path,
            'codec': audio_stream.get('codec_name'),
            'sample_rate': int(audio_stream.get('sample_rate', 0)),
            'channels': audio_stream.get('channels'),
            'bit_depth': audio_stream.get('bits_per_sample'),
            'duration': float(data.get('format', {}).get('duration', 0)),
            'bitrate': int(data.get('format', {}).get('bit_rate', 0)),
            'file_size': os.path.getsize(file_path)
        }
    except Exception as e:
        print(f"分析文件 {file_path} 时出错: {e}")
        return None

def analyze_flac_files(music_dir):
    """分析指定目录下的所有FLAC文件"""
    music_path = Path(music_dir).expanduser()
    
    if not music_path.exists():
        print(f"目录不存在: {music_path}")
        return
    
    print(f"正在分析目录: {music_path}")
    print("=" * 80)
    
    flac_files = list(music_path.rglob("*.flac"))
    
    if not flac_files:
        print("未找到FLAC文件")
        return
    
    print(f"找到 {len(flac_files)} 个FLAC文件")
    print()
    
    # 统计信息
    sample_rates = {}
    bit_depths = {}
    channels_count = {}
    problematic_files = []
    
    for i, flac_file in enumerate(flac_files, 1):
        print(f"[{i}/{len(flac_files)}] 分析: {flac_file.name}")
        
        info = get_audio_info(str(flac_file))
        if not info:
            print(f"  ❌ 无法分析文件")
            continue
            
        # 显示文件信息
        print(f"  📁 路径: {flac_file.parent}")
        print(f"  🎵 编码: {info['codec']}")
        print(f"  📊 采样率: {info['sample_rate']} Hz")
        print(f"  🎚️  位深度: {info['bit_depth']} bit")
        print(f"  🔊 声道数: {info['channels']}")
        print(f"  ⏱️  时长: {info['duration']:.2f} 秒")
        print(f"  💾 文件大小: {info['file_size'] / 1024 / 1024:.2f} MB")
        print(f"  📈 比特率: {info['bitrate']} bps")
        
        # 统计
        sr = info['sample_rate']
        bd = info['bit_depth']
        ch = info['channels']
        
        sample_rates[sr] = sample_rates.get(sr, 0) + 1
        if bd:
            bit_depths[bd] = bit_depths.get(bd, 0) + 1
        channels_count[ch] = channels_count.get(ch, 0) + 1
        
        # 检查是否需要转换（随身听通常支持44.1kHz/16bit）
        needs_conversion = False
        reasons = []
        
        if sr > 48000:
            needs_conversion = True
            reasons.append(f"高采样率({sr}Hz)")
            
        if bd and bd > 16:
            needs_conversion = True
            reasons.append(f"高位深度({bd}bit)")
            
        if needs_conversion:
            problematic_files.append({
                'file': str(flac_file),
                'reasons': reasons,
                'current': f"{sr}Hz/{bd}bit/{ch}ch"
            })
            print(f"  ⚠️  需要转换: {', '.join(reasons)}")
        else:
            print(f"  ✅ 兼容随身听")
            
        print()
    
    # 显示统计摘要
    print("=" * 80)
    print("📊 统计摘要")
    print("=" * 80)
    
    print("\n🎵 采样率分布:")
    for sr, count in sorted(sample_rates.items()):
        print(f"  {sr:>6} Hz: {count:>3} 个文件")
    
    print("\n🎚️ 位深度分布:")
    for bd, count in sorted(bit_depths.items()):
        if bd:
            print(f"  {bd:>2} bit: {count:>3} 个文件")
    
    print("\n🔊 声道数分布:")
    for ch, count in sorted(channels_count.items()):
        print(f"  {ch:>1} 声道: {count:>3} 个文件")
    
    print(f"\n⚠️ 需要转换的文件: {len(problematic_files)} 个")
    
    if problematic_files:
        print("\n需要转换的文件列表:")
        for item in problematic_files:
            print(f"  📁 {Path(item['file']).name}")
            print(f"     当前格式: {item['current']}")
            print(f"     原因: {', '.join(item['reasons'])}")
            print()

if __name__ == "__main__":
    music_dir = "~/Desktop/music"
    analyze_flac_files(music_dir)