#!/usr/bin/env python3
"""
FLAC文件规范化转换工具
将高采样率/高位深度的FLAC文件转换为随身听兼容的格式
"""

import os
import subprocess
import json
import sys
import shutil
from pathlib import Path
from datetime import datetime

class FlacConverter:
    def __init__(self, input_dir, output_dir=None, target_sample_rate=44100, target_bit_depth=16):
        """
        初始化转换器
        
        Args:
            input_dir: 输入目录
            output_dir: 输出目录，如果为None则在输入目录下创建converted文件夹
            target_sample_rate: 目标采样率，默认44100Hz
            target_bit_depth: 目标位深度，默认16bit
        """
        self.input_dir = Path(input_dir).expanduser()
        self.target_sample_rate = target_sample_rate
        self.target_bit_depth = target_bit_depth
        
        if output_dir:
            self.output_dir = Path(output_dir).expanduser()
        else:
            self.output_dir = self.input_dir / "converted"
        
        # 创建输出目录
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 统计信息
        self.stats = {
            'total_files': 0,
            'converted_files': 0,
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
                'bitrate': int(data.get('format', {}).get('bit_rate', 0))
            }
        except Exception as e:
            print(f"获取文件信息失败 {file_path}: {e}")
            return None
    
    def needs_conversion(self, audio_info):
        """判断是否需要转换"""
        if not audio_info:
            return False
            
        sample_rate = audio_info.get('sample_rate', 0)
        
        # 检查采样率 - 如果低于44.1kHz或高于48kHz则需要转换
        if sample_rate > 0 and (sample_rate < 44100 or sample_rate > 48000):
            return True
            
        return False
    
    def convert_file(self, input_file, output_file, audio_info=None):
        """转换单个文件"""
        try:
            # 确保输出目录存在
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            # 确定目标采样率（最低44.1kHz）
            if audio_info and audio_info.get('sample_rate'):
                original_sample_rate = audio_info['sample_rate']
                if original_sample_rate < 44100:
                    target_sample_rate = 44100  # 升采样到44.1kHz
                elif original_sample_rate > 48000:
                    target_sample_rate = self.target_sample_rate  # 降采样
                else:
                    target_sample_rate = original_sample_rate  # 保持原有采样率
            else:
                target_sample_rate = self.target_sample_rate
            
            # 构建ffmpeg命令
            cmd = [
                'ffmpeg', '-i', str(input_file),
                '-ar', str(target_sample_rate),  # 设置采样率
                '-c:a', 'flac',  # 使用FLAC编码器
                '-compression_level', '8',  # 最高压缩级别
                '-y',  # 覆盖输出文件
                str(output_file)
            ]
            
            # 根据原始位深度设置目标位深度
            if audio_info and audio_info.get('bit_depth') and audio_info['bit_depth'] > 0:
                original_bit_depth = audio_info['bit_depth']
                if original_bit_depth == 24:
                    cmd.insert(-2, '-sample_fmt')
                    cmd.insert(-2, 's32')  # 24bit使用s32格式
                elif original_bit_depth == 16:
                    cmd.insert(-2, '-sample_fmt')
                    cmd.insert(-2, 's16')  # 16bit使用s16格式
                else:
                    # 其他位深度，保持原有格式（不指定sample_fmt让ffmpeg自动处理）
                    pass
            else:
                # 如果无法获取原始位深度，尝试保持原有格式
                # 不指定sample_fmt参数，让ffmpeg自动选择最佳格式
                pass
            
            # 执行转换
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                return True
            else:
                print(f"转换失败: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"转换文件时出错 {input_file}: {e}")
            return False
    
    def preserve_metadata(self, source_file, target_file):
        """保留元数据"""
        try:
            # 使用ffmpeg复制元数据
            cmd = [
                'ffmpeg', '-i', str(target_file), '-i', str(source_file),
                '-map', '0:a', '-map_metadata', '1',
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
            print(f"保留元数据失败 {source_file}: {e}")
            return False
    
    def convert_directory(self, preserve_structure=True):
        """转换整个目录"""
        print(f"开始转换目录: {self.input_dir}")
        print(f"输出目录: {self.output_dir}")
        print(f"目标格式: {self.target_sample_rate}Hz/{self.target_bit_depth}bit")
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
            
            # 检查是否需要转换
            if not self.needs_conversion(audio_info):
                print(f"  ✅ 文件已兼容，跳过转换")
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
            
            # 确定目标采样率和位深度
            original_sample_rate = audio_info.get('sample_rate', 0)
            target_bit_depth = audio_info.get('bit_depth', self.target_bit_depth)
            
            if original_sample_rate < 44100:
                final_sample_rate = 44100  # 升采样到44.1kHz
            elif original_sample_rate > 48000:
                final_sample_rate = self.target_sample_rate  # 降采样
            else:
                final_sample_rate = original_sample_rate  # 保持原有采样率
            
            print(f"  🔄 转换中...")
            print(f"     原格式: {audio_info['sample_rate']}Hz/{audio_info.get('bit_depth', '?')}bit")
            print(f"     目标格式: {final_sample_rate}Hz/{target_bit_depth}bit")
            
            # 执行转换
            if self.convert_file(flac_file, output_file, audio_info):
                # 保留元数据
                if self.preserve_metadata(flac_file, output_file):
                    print(f"  ✅ 转换完成（包含元数据）")
                else:
                    print(f"  ✅ 转换完成（元数据可能丢失）")
                
                # 记录转换后文件大小
                converted_size = output_file.stat().st_size
                self.stats['total_size_after'] += converted_size
                self.stats['converted_files'] += 1
                
                # 显示文件大小变化
                size_change = ((converted_size - original_size) / original_size) * 100
                print(f"     大小变化: {original_size/1024/1024:.1f}MB → {converted_size/1024/1024:.1f}MB ({size_change:+.1f}%)")
                
            else:
                print(f"  ❌ 转换失败")
                self.stats['failed_files'] += 1
            
            print()
        
        # 显示统计信息
        self.print_summary()
    
    def print_summary(self):
        """打印转换摘要"""
        print("=" * 80)
        print("📊 转换摘要")
        print("=" * 80)
        
        print(f"总文件数: {self.stats['total_files']}")
        print(f"转换文件数: {self.stats['converted_files']}")
        print(f"跳过文件数: {self.stats['skipped_files']}")
        print(f"失败文件数: {self.stats['failed_files']}")
        
        if self.stats['total_size_before'] > 0:
            size_before_mb = self.stats['total_size_before'] / 1024 / 1024
            size_after_mb = self.stats['total_size_after'] / 1024 / 1024
            size_change = ((self.stats['total_size_after'] - self.stats['total_size_before']) / self.stats['total_size_before']) * 100
            
            print(f"\n总大小变化:")
            print(f"  转换前: {size_before_mb:.1f} MB")
            print(f"  转换后: {size_after_mb:.1f} MB")
            print(f"  变化: {size_change:+.1f}%")
        
        print(f"\n输出目录: {self.output_dir}")

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='FLAC文件规范化转换工具')
    parser.add_argument('input_dir', nargs='?', default='~/Desktop/music', 
                       help='输入目录路径 (默认: ~/Desktop/music)')
    parser.add_argument('-o', '--output', help='输出目录路径')
    parser.add_argument('-r', '--sample-rate', type=int, default=44100,
                       help='目标采样率 (默认: 44100)')
    parser.add_argument('-b', '--bit-depth', type=int, default=16,
                       help='目标位深度 (默认: 16)')
    parser.add_argument('--no-structure', action='store_true',
                       help='不保持目录结构')
    
    args = parser.parse_args()
    
    # 创建转换器
    converter = FlacConverter(
        input_dir=args.input_dir,
        output_dir=args.output,
        target_sample_rate=args.sample_rate,
        target_bit_depth=args.bit_depth
    )
    
    # 开始转换
    converter.convert_directory(preserve_structure=not args.no_structure)

if __name__ == "__main__":
    main()