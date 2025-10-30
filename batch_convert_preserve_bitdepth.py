#!/usr/bin/env python3
"""
保持位深度的FLAC转换工具
只降低采样率，保持原有位深度
"""

import os
import sys
from pathlib import Path
from flac_converter import FlacConverter

def main():
    """主函数 - 保持位深度的批量转换"""
    
    # 配置参数
    input_dir = "~/Desktop/music"
    output_dir = "~/Desktop/music-format-preserve-bitdepth"
    target_sample_rate = 44100  # 44.1kHz - 标准CD采样率
    # 注意：位深度将保持原有值
    
    print("🎵 FLAC文件转换工具（保持原有位深度）")
    print("=" * 60)
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    print(f"目标采样率: {target_sample_rate}Hz")
    print("位深度: 保持原有（24bit保持24bit，16bit保持16bit）")
    print("=" * 60)
    
    # 确认是否继续
    response = input("是否开始批量转换？(y/N): ").strip().lower()
    if response not in ['y', 'yes', '是']:
        print("取消转换")
        return
    
    try:
        # 创建转换器
        converter = FlacConverter(
            input_dir=input_dir,
            output_dir=output_dir,
            target_sample_rate=target_sample_rate,
            target_bit_depth=16  # 这个参数现在只作为默认值，实际会保持原有位深度
        )
        
        # 开始批量转换
        converter.convert_directory(preserve_structure=True)
        
        print("\n🎉 批量转换完成！")
        print(f"转换后的文件保存在: {converter.output_dir}")
        print("\n💡 提示:")
        print("- 采样率已降低到44.1kHz，提升兼容性")
        print("- 位深度保持原有值，保证音质")
        print("- 原始文件保持不变")
        print("- 文件大小适度减小")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断转换")
    except Exception as e:
        print(f"\n❌ 转换过程中出现错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()