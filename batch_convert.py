#!/usr/bin/env python3
"""
批量FLAC规范化工具
一键将所有不规范的FLAC文件转换为随身听兼容格式
"""

import os
import sys
from pathlib import Path
from flac_converter import FlacConverter

def main():
    """主函数 - 批量转换所有FLAC文件"""
    
    # 配置参数
    input_dir = "~/Desktop/music"
    output_dir = "~/Desktop/music_converted"
    target_sample_rate = 44100  # 44.1kHz - 标准CD质量
    target_bit_depth = 16       # 16bit - 随身听兼容
    
    print("🎵 FLAC文件规范化工具")
    print("=" * 60)
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    print(f"目标格式: {target_sample_rate}Hz/{target_bit_depth}bit")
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
            target_bit_depth=target_bit_depth
        )
        
        # 开始批量转换
        converter.convert_directory(preserve_structure=True)
        
        print("\n🎉 批量转换完成！")
        print(f"转换后的文件保存在: {converter.output_dir}")
        print("\n💡 提示:")
        print("- 转换后的文件可以在大多数随身听设备上正常播放")
        print("- 原始文件保持不变")
        print("- 如果需要，可以删除原始文件以节省空间")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断转换")
    except Exception as e:
        print(f"\n❌ 转换过程中出现错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()