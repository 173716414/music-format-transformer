#!/usr/bin/env python3
"""
交互式FLAC转换工具
允许用户选择不同的采样率和位深度组合
"""

import os
import sys
from pathlib import Path
from flac_converter import FlacConverter

def show_menu():
    """显示转换选项菜单"""
    print("\n🎵 FLAC文件转换工具 - 选择转换模式")
    print("=" * 60)
    print("请选择转换模式:")
    print()
    print("1. 高保真模式 (96kHz/24bit)")
    print("   - 采样率: 96kHz")
    print("   - 位深度: 24bit")
    print("   - 适用: 高端音响设备")
    print("   - 文件大小: 最大")
    print()
    print("2. 高质量模式 (96kHz/16bit)")
    print("   - 采样率: 96kHz")
    print("   - 位深度: 16bit")
    print("   - 适用: 高质量便携设备")
    print("   - 文件大小: 中等偏大")
    print()
    print("3. 标准高质量模式 (44.1kHz/24bit)")
    print("   - 采样率: 44.1kHz")
    print("   - 位深度: 24bit")
    print("   - 适用: 高质量便携设备")
    print("   - 文件大小: 中等")
    print()
    print("4. CD标准模式 (44.1kHz/16bit)")
    print("   - 采样率: 44.1kHz")
    print("   - 位深度: 16bit")
    print("   - 适用: 大部分设备")
    print("   - 文件大小: 较小")
    print()
    print("5. 自定义模式")
    print("   - 自定义采样率和位深度")
    print()
    print("6. 保持原有位深度模式 (44.1kHz/原位深度)")
    print("   - 采样率: 44.1kHz")
    print("   - 位深度: 保持原有")
    print("   - 适用: 平衡音质和兼容性")
    print()
    print("0. 退出")
    print("=" * 60)

def get_custom_settings():
    """获取自定义设置"""
    print("\n📝 自定义设置")
    print("-" * 30)
    
    # 选择采样率
    print("选择采样率:")
    print("1. 96000 Hz (高保真)")
    print("2. 48000 Hz (高质量)")
    print("3. 44100 Hz (CD标准)")
    print("4. 自定义")
    
    while True:
        choice = input("请选择采样率 (1-4): ").strip()
        if choice == "1":
            sample_rate = 96000
            break
        elif choice == "2":
            sample_rate = 48000
            break
        elif choice == "3":
            sample_rate = 44100
            break
        elif choice == "4":
            while True:
                try:
                    sample_rate = int(input("请输入采样率 (Hz): "))
                    if sample_rate > 0:
                        break
                    else:
                        print("采样率必须大于0")
                except ValueError:
                    print("请输入有效的数字")
            break
        else:
            print("无效选择，请重新输入")
    
    # 选择位深度
    print("\n选择位深度:")
    print("1. 24 bit (高保真)")
    print("2. 16 bit (标准)")
    print("3. 保持原有位深度")
    
    while True:
        choice = input("请选择位深度 (1-3): ").strip()
        if choice == "1":
            bit_depth = 24
            preserve_bit_depth = False
            break
        elif choice == "2":
            bit_depth = 16
            preserve_bit_depth = False
            break
        elif choice == "3":
            bit_depth = 16  # 默认值，实际会保持原有
            preserve_bit_depth = True
            break
        else:
            print("无效选择，请重新输入")
    
    return sample_rate, bit_depth, preserve_bit_depth

def get_directories():
    """获取输入和输出目录"""
    print("\n📁 目录设置")
    print("-" * 30)
    
    # 输入目录
    default_input = "~/Desktop/music"
    input_dir = input(f"输入目录 (默认: {default_input}): ").strip()
    if not input_dir:
        input_dir = default_input
    
    # 输出目录
    default_output = "~/Desktop/music-converted"
    output_dir = input(f"输出目录 (默认: {default_output}): ").strip()
    if not output_dir:
        output_dir = default_output
    
    # 是否保留非FLAC文件
    print("\n🎵 非FLAC文件处理")
    print("-" * 30)
    print("是否保留非FLAC格式文件（如MP3、WAV等）？")
    print("选择 '是' 将复制这些文件到输出目录")
    print("选择 '否' 将只处理FLAC文件")
    
    while True:
        preserve_choice = input("保留非FLAC文件？(Y/n): ").strip().lower()
        if preserve_choice in ['', 'y', 'yes', '是']:
            preserve_non_flac = True
            break
        elif preserve_choice in ['n', 'no', '否']:
            preserve_non_flac = False
            break
        else:
            print("请输入 y/n 或直接回车（默认保留）")
    
    return input_dir, output_dir, preserve_non_flac

def create_custom_converter(sample_rate, bit_depth, preserve_bit_depth, input_dir, output_dir, preserve_non_flac=True):
    """创建自定义转换器"""
    
    class CustomFlacConverter(FlacConverter):
        def __init__(self, input_dir, output_dir, target_sample_rate, target_bit_depth, preserve_bit_depth=False, preserve_non_flac=True):
            super().__init__(input_dir, output_dir, target_sample_rate, target_bit_depth)
            self.preserve_bit_depth = preserve_bit_depth
            self.preserve_non_flac = preserve_non_flac
        
        def needs_conversion(self, audio_info):
            """判断是否需要转换"""
            if not audio_info:
                return False
                
            sample_rate = audio_info.get('sample_rate', 0)
            bit_depth = audio_info.get('bit_depth', 0)
            
            # 检查采样率
            if sample_rate != self.target_sample_rate:
                return True
            
            # 如果不保持原有位深度，检查位深度
            if not self.preserve_bit_depth and bit_depth != self.target_bit_depth:
                return True
                
            return False
        
        def convert_file(self, input_file, output_file, audio_info=None):
            """转换单个文件"""
            try:
                # 确保输出目录存在
                output_file.parent.mkdir(parents=True, exist_ok=True)
                
                # 构建ffmpeg命令
                cmd = [
                    'ffmpeg', '-i', str(input_file),
                    '-ar', str(self.target_sample_rate),  # 设置采样率
                    '-c:a', 'flac',  # 使用FLAC编码器
                    '-compression_level', '8',  # 最高压缩级别
                    '-y',  # 覆盖输出文件
                    str(output_file)
                ]
                
                # 设置位深度
                if self.preserve_bit_depth and audio_info and audio_info.get('bit_depth'):
                    # 保持原有位深度
                    original_bit_depth = audio_info['bit_depth']
                    if original_bit_depth == 24:
                        cmd.insert(-2, '-sample_fmt')
                        cmd.insert(-2, 's32')  # 24bit使用s32格式
                    elif original_bit_depth == 16:
                        cmd.insert(-2, '-sample_fmt')
                        cmd.insert(-2, 's16')  # 16bit使用s16格式
                else:
                    # 使用指定位深度
                    if self.target_bit_depth == 24:
                        cmd.insert(-2, '-sample_fmt')
                        cmd.insert(-2, 's32')  # 24bit使用s32格式
                    elif self.target_bit_depth == 16:
                        cmd.insert(-2, '-sample_fmt')
                        cmd.insert(-2, 's16')  # 16bit使用s16格式
                
                # 执行转换
                import subprocess
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    return True
                else:
                    print(f"转换失败: {result.stderr}")
                    return False
                    
            except Exception as e:
                print(f"转换文件时出错 {input_file}: {e}")
                return False
        
        def convert_directory(self, preserve_structure=True):
            """转换整个目录（重写显示信息）"""
            print(f"开始转换目录: {self.input_dir}")
            print(f"输出目录: {self.output_dir}")
            if self.preserve_bit_depth:
                print(f"目标格式: {self.target_sample_rate}Hz/保持原位深度")
            else:
                print(f"目标格式: {self.target_sample_rate}Hz/{self.target_bit_depth}bit")
            print(f"非FLAC文件: {'保留' if self.preserve_non_flac else '忽略'}")
            print("=" * 80)
            
            # 查找所有FLAC文件
            flac_files = list(self.input_dir.rglob("*.flac"))
            
            # 如果需要保留非FLAC文件，查找所有音频文件
            non_flac_files = []
            if self.preserve_non_flac:
                audio_extensions = ['*.mp3', '*.wav', '*.m4a', '*.aac', '*.ogg', '*.wma', '*.ape', '*.dsd', '*.dsf']
                for ext in audio_extensions:
                    non_flac_files.extend(list(self.input_dir.rglob(ext)))
                    # 也查找大写扩展名
                    non_flac_files.extend(list(self.input_dir.rglob(ext.upper())))
            
            if not flac_files and not non_flac_files:
                print("未找到音频文件")
                return
            
            total_files = len(flac_files) + len(non_flac_files)
            self.stats['total_files'] = total_files
            print(f"找到 {len(flac_files)} 个FLAC文件")
            if non_flac_files:
                print(f"找到 {len(non_flac_files)} 个非FLAC音频文件")
            print()
            
            file_counter = 0
            
            # 处理FLAC文件
            for flac_file in flac_files:
                file_counter += 1
                print(f"[{file_counter}/{total_files}] 处理FLAC: {flac_file.name}")
                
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
                    print(f"  ✅ 文件已符合目标格式，直接复制")
                    self.stats['skipped_files'] += 1
                    
                    # 复制文件到输出目录
                    if preserve_structure:
                        relative_path = flac_file.relative_to(self.input_dir)
                        output_file = self.output_dir / relative_path
                    else:
                        output_file = self.output_dir / flac_file.name
                    
                    output_file.parent.mkdir(parents=True, exist_ok=True)
                    import shutil
                    shutil.copy2(flac_file, output_file)
                    self.stats['total_size_after'] += output_file.stat().st_size
                    continue
                
                # 确定输出文件路径
                if preserve_structure:
                    relative_path = flac_file.relative_to(self.input_dir)
                    output_file = self.output_dir / relative_path
                else:
                    output_file = self.output_dir / flac_file.name
                
                # 显示转换信息
                if self.preserve_bit_depth:
                    target_bit_depth = audio_info.get('bit_depth', self.target_bit_depth)
                    print(f"  🔄 转换中...")
                    print(f"     原格式: {audio_info['sample_rate']}Hz/{audio_info.get('bit_depth', '?')}bit")
                    print(f"     目标格式: {self.target_sample_rate}Hz/{target_bit_depth}bit")
                else:
                    print(f"  🔄 转换中...")
                    print(f"     原格式: {audio_info['sample_rate']}Hz/{audio_info.get('bit_depth', '?')}bit")
                    print(f"     目标格式: {self.target_sample_rate}Hz/{self.target_bit_depth}bit")
                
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
            
            # 处理非FLAC文件
            if self.preserve_non_flac and non_flac_files:
                print("处理非FLAC音频文件...")
                print("-" * 40)
                
                for audio_file in non_flac_files:
                    file_counter += 1
                    print(f"[{file_counter}/{total_files}] 复制: {audio_file.name}")
                    
                    try:
                        # 确定输出文件路径
                        if preserve_structure:
                            relative_path = audio_file.relative_to(self.input_dir)
                            output_file = self.output_dir / relative_path
                        else:
                            output_file = self.output_dir / audio_file.name
                        
                        # 创建输出目录
                        output_file.parent.mkdir(parents=True, exist_ok=True)
                        
                        # 复制文件
                        import shutil
                        shutil.copy2(audio_file, output_file)
                        
                        # 记录文件大小
                        file_size = audio_file.stat().st_size
                        self.stats['total_size_before'] += file_size
                        self.stats['total_size_after'] += file_size
                        self.stats['skipped_files'] += 1
                        
                        print(f"  ✅ 复制完成 ({file_size/1024/1024:.1f}MB)")
                        
                    except Exception as e:
                        print(f"  ❌ 复制失败: {e}")
                        self.stats['failed_files'] += 1
                    
                    print()
            
            # 显示统计信息
            self.print_summary()
    
    return CustomFlacConverter(input_dir, output_dir, sample_rate, bit_depth, preserve_bit_depth, preserve_non_flac)

def main():
    """主函数"""
    while True:
        show_menu()
        
        choice = input("请选择模式 (0-6): ").strip()
        
        if choice == "0":
            print("退出程序")
            break
        elif choice == "1":
            # 高保真模式 (96kHz/24bit)
            sample_rate, bit_depth, preserve_bit_depth = 96000, 24, False
            mode_name = "高保真模式 (96kHz/24bit)"
        elif choice == "2":
            # 高质量模式 (96kHz/16bit)
            sample_rate, bit_depth, preserve_bit_depth = 96000, 16, False
            mode_name = "高质量模式 (96kHz/16bit)"
        elif choice == "3":
            # 标准高质量模式 (44.1kHz/24bit)
            sample_rate, bit_depth, preserve_bit_depth = 44100, 24, False
            mode_name = "标准高质量模式 (44.1kHz/24bit)"
        elif choice == "4":
            # CD标准模式 (44.1kHz/16bit)
            sample_rate, bit_depth, preserve_bit_depth = 44100, 16, False
            mode_name = "CD标准模式 (44.1kHz/16bit)"
        elif choice == "5":
            # 自定义模式
            sample_rate, bit_depth, preserve_bit_depth = get_custom_settings()
            if preserve_bit_depth:
                mode_name = f"自定义模式 ({sample_rate}Hz/保持原位深度)"
            else:
                mode_name = f"自定义模式 ({sample_rate}Hz/{bit_depth}bit)"
        elif choice == "6":
            # 保持原有位深度模式
            sample_rate, bit_depth, preserve_bit_depth = 44100, 16, True
            mode_name = "保持原有位深度模式 (44.1kHz/原位深度)"
        else:
            print("无效选择，请重新输入")
            continue
        
        # 获取目录设置
        input_dir, output_dir, preserve_non_flac = get_directories()
        
        # 确认设置
        print(f"\n📋 转换设置确认")
        print("=" * 40)
        print(f"模式: {mode_name}")
        print(f"输入目录: {input_dir}")
        print(f"输出目录: {output_dir}")
        print(f"非FLAC文件: {'保留' if preserve_non_flac else '忽略'}")
        print("=" * 40)
        
        confirm = input("确认开始转换？(y/N): ").strip().lower()
        if confirm not in ['y', 'yes', '是']:
            print("取消转换，返回主菜单")
            continue
        
        try:
            # 创建转换器并开始转换
            converter = create_custom_converter(
                sample_rate, bit_depth, preserve_bit_depth, 
                input_dir, output_dir, preserve_non_flac
            )
            
            converter.convert_directory(preserve_structure=True)
            
            print(f"\n🎉 转换完成！")
            print(f"转换后的文件保存在: {converter.output_dir}")
            
            # 询问是否继续
            continue_choice = input("\n是否继续转换其他模式？(y/N): ").strip().lower()
            if continue_choice not in ['y', 'yes', '是']:
                break
                
        except KeyboardInterrupt:
            print("\n\n⚠️ 用户中断转换")
            break
        except Exception as e:
            print(f"\n❌ 转换过程中出现错误: {e}")
            input("按回车键继续...")

if __name__ == "__main__":
    main()