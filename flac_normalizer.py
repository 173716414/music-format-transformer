#!/usr/bin/env python3
"""
FLAC文件规范化工具（保持原采样率）
规范化FLAC文件格式，但保持原有的采样率和位深度
主要用于修复文件头信息、优化压缩、统一编码参数等
"""

import os
import subprocess
import json
import sys
import shutil
from pathlib import Path
from datetime import datetime

class FlacNormalizer:
    def __init__(self, input_dir, output_dir=None):
        """
        初始化规范化器
        
        Args:
            input_dir: 输入目录
            output_dir: 输出目录，如果为None则在输入目录下创建normalized文件夹
        """
        self.input_dir = Path(input_dir).expanduser()
        
        if output_dir:
            self.output_dir = Path(output_dir).expanduser()
        else:
            self.output_dir = self.input_dir / "normalized"
        
        # 创建输出目录
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 统计信息
        self.stats = {
            'total_files': 0,
            'normalized_files': 0,
            'skipped_files': 0,
            'failed_files': 0,
            'total_size_before': 0,
            'total_size_after': 0
        }
    
    def get_audio_info(self, file_path):
        """获取音频文件信息"""
        try:
            cmd = [
                'ffprobe', '-v', 'quiet', '-print_format', 'json',
                '-show_format', '-show_streams', str(file_path)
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
                'codec': audio_stream.get('codec_name'),
                'sample_rate': int(audio_stream.get('sample_rate', 0)),
                'channels': audio_stream.get('channels'),
                'bit_depth': audio_stream.get('bits_per_sample'),
                'duration': float(data.get('format', {}).get('duration', 0)),
                'bitrate': int(data.get('format', {}).get('bit_rate', 0)),
                'encoder': data.get('format', {}).get('tags', {}).get('encoder', 'unknown')
            }
        except Exception as e:
            print(f"获取文件信息失败 {file_path}: {e}")
            return None
    
    def needs_normalization(self, audio_info, file_path):
        """判断是否需要规范化"""
        if not audio_info:
            return False, []
        
        reasons = []
        
        # 检查编码器信息
        encoder = audio_info.get('encoder', '').lower()
        if 'lavf' not in encoder and 'flac' not in encoder:
            reasons.append("非标准编码器")
        
        # 检查文件完整性（通过尝试解码一小部分）
        try:
            cmd = [
                'ffmpeg', '-v', 'quiet', '-i', str(file_path),
                '-t', '1', '-f', 'null', '-'
            ]
            result = subprocess.run(cmd, capture_output=True)
            if result.returncode != 0:
                reasons.append("文件可能损坏")
        except:
            reasons.append("无法验证文件完整性")
        
        # 检查是否有不必要的流（如多个封面图片）
        try:
            cmd = [
                'ffprobe', '-v', 'quiet', '-show_streams', 
                '-select_streams', 'v', str(file_path)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.stdout.count('Stream') > 1:
                reasons.append("包含多个视频流")
        except:
            pass
        
        return len(reasons) > 0, reasons
    
    def normalize_file(self, input_file, output_file, audio_info):
        """规范化单个文件"""
        try:
            # 确保输出目录存在
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # 构建ffmpeg命令 - 保持原有采样率和位深度
            cmd = [
                'ffmpeg', '-i', str(input_file),
                '-c:a', 'flac',  # 使用FLAC编码器
                '-compression_level', '8',  # 最高压缩级别
                '-map', '0:a:0',  # 只映射第一个音频流
                '-map', '0:v:0?',  # 可选地映射第一个视频流（封面）
                '-disposition:v:0', 'attached_pic',  # 标记为附加图片
                '-y',  # 覆盖输出文件
                str(output_file)
            ]
            
            # 如果有采样率信息，明确指定（保持原有）
            if audio_info and audio_info.get('sample_rate'):
                cmd.insert(-2, '-ar')
                cmd.insert(-2, str(audio_info['sample_rate']))
            
            # 如果有位深度信息，明确指定（保持原有）
            if audio_info and audio_info.get('bit_depth'):
                if audio_info['bit_depth'] == 16:
                    cmd.insert(-2, '-sample_fmt')
                    cmd.insert(-2, 's16')
                elif audio_info['bit_depth'] == 24:
                    cmd.insert(-2, '-sample_fmt')
                    cmd.insert(-2, 's32')
            
            # 执行规范化
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return True
            else:
                print(f"规范化失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"规范化文件时出错 {input_file}: {e}")
            return False
    
    def copy_metadata(self, source_file, target_file):
        """复制元数据"""
        try:
            # 使用ffmpeg复制所有元数据
            cmd = [
                'ffmpeg', '-i', str(target_file), '-i', str(source_file),
                '-map', '0', '-map_metadata', '1',
                '-c', 'copy', '-y',
                str(target_file) + '.tmp'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                # 替换原文件
                shutil.move(str(target_file) + '.tmp', str(target_file))
                return True
            else:
                # 删除临时文件
                temp_file = Path(str(target_file) + '.tmp')
                if temp_file.exists():
                    temp_file.unlink()
                return False
                
        except Exception as e:
            print(f"复制元数据失败 {source_file}: {e}")
            return False
    
    def normalize_directory(self, preserve_structure=True):
        """规范化整个目录"""
        print(f"开始规范化目录: {self.input_dir}")
        print(f"输出目录: {self.output_dir}")
        print("规范化模式: 保持原有采样率和位深度")
        print("=" * 80)
        
        # 查找所有FLAC文件
        flac_files = list(self.input_dir.rglob("*.flac"))
        
        if not flac_files:
            print("未找到FLAC文件")
            return
        
        self.stats['total_files'] = len(flac_files)
        print(f"找到 {len(flac_files)} 个FLAC文件")
        print()
        
        for i, flac_file in enumerate(flac_files, 1):
            print(f"[{i}/{len(flac_files)}] 处理: {flac_file.name}")
            
            # 获取文件信息
            audio_info = self.get_audio_info(flac_file)
            if not audio_info:
                print(f"  ❌ 无法读取文件信息，跳过")
                self.stats['failed_files'] += 1
                continue
            
            # 记录原始文件大小
            original_size = flac_file.stat().st_size
            self.stats['total_size_before'] += original_size
            
            # 显示文件信息
            print(f"  📊 当前格式: {audio_info['sample_rate']}Hz/{audio_info.get('bit_depth', '?')}bit/{audio_info['channels']}ch")
            print(f"  🎵 编码器: {audio_info.get('encoder', 'unknown')}")
            
            # 检查是否需要规范化
            needs_norm, reasons = self.needs_normalization(audio_info, flac_file)
            
            if not needs_norm:
                print(f"  ✅ 文件已规范，直接复制")
                self.stats['skipped_files'] += 1
                
                # 如果保持目录结构，复制文件到输出目录
                if preserve_structure:
                    relative_path = flac_file.relative_to(self.input_dir)
                    output_file = self.output_dir / relative_path
                    output_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(flac_file, output_file)
                    self.stats['total_size_after'] += output_file.stat().st_size
                
                continue
            
            # 确定输出文件路径
            if preserve_structure:
                relative_path = flac_file.relative_to(self.input_dir)
                output_file = self.output_dir / relative_path
            else:
                output_file = self.output_dir / flac_file.name
            
            print(f"  🔄 规范化中...")
            print(f"     原因: {', '.join(reasons)}")
            print(f"     保持格式: {audio_info['sample_rate']}Hz/{audio_info.get('bit_depth', '?')}bit")
            
            # 执行规范化
            if self.normalize_file(flac_file, output_file, audio_info):
                # 复制元数据
                if self.copy_metadata(flac_file, output_file):
                    print(f"  ✅ 规范化完成（包含元数据）")
                else:
                    print(f"  ✅ 规范化完成（元数据可能丢失）")
                
                # 记录规范化后文件大小
                normalized_size = output_file.stat().st_size
                self.stats['total_size_after'] += normalized_size
                self.stats['normalized_files'] += 1
                
                # 显示文件大小变化
                size_change = ((normalized_size - original_size) / original_size) * 100
                print(f"     大小变化: {original_size/1024/1024:.1f}MB → {normalized_size/1024/1024:.1f}MB ({size_change:+.1f}%)")
                
            else:
                print(f"  ❌ 规范化失败")
                self.stats['failed_files'] += 1
            
            print()
        
        # 显示统计信息
        self.print_summary()
    
    def print_summary(self):
        """打印规范化摘要"""
        print("=" * 80)
        print("📊 规范化摘要")
        print("=" * 80)
        
        print(f"总文件数: {self.stats['total_files']}")
        print(f"规范化文件数: {self.stats['normalized_files']}")
        print(f"跳过文件数: {self.stats['skipped_files']}")
        print(f"失败文件数: {self.stats['failed_files']}")
        
        if self.stats['total_size_before'] > 0:
            size_before_mb = self.stats['total_size_before'] / 1024 / 1024
            size_after_mb = self.stats['total_size_after'] / 1024 / 1024
            size_change = ((self.stats['total_size_after'] - self.stats['total_size_before']) / self.stats['total_size_before']) * 100
            
            print(f"\n总大小变化:")
            print(f"  规范化前: {size_before_mb:.1f} MB")
            print(f"  规范化后: {size_after_mb:.1f} MB")
            print(f"  变化: {size_change:+.1f}%")
        
        print(f"\n输出目录: {self.output_dir}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='FLAC文件规范化工具（保持原采样率）')
    parser.add_argument('input_dir', nargs='?', default='~/Desktop/music', 
                       help='输入目录路径 (默认: ~/Desktop/music)')
    parser.add_argument('-o', '--output', help='输出目录路径')
    parser.add_argument('--no-structure', action='store_true',
                       help='不保持目录结构')
    
    args = parser.parse_args()
    
    # 创建规范化器
    normalizer = FlacNormalizer(
        input_dir=args.input_dir,
        output_dir=args.output
    )
    
    # 开始规范化
    normalizer.normalize_directory(preserve_structure=not args.no_structure)

if __name__ == "__main__":
    main()