#!/usr/bin/env python3
"""
批量FLAC规范化工具（保持原采样率）
一键规范化所有FLAC文件，但保持原有的音频参数
"""

import os
import sys
from pathlib import Path
from flac_normalizer import FlacNormalizer

def main():
    """主函数 - 批量规范化所有FLAC文件"""
    
    # 配置参数
    input_dir = "~/Desktop/music"
    output_dir = "~/Desktop/music_normalized"
    
    print("🎵 FLAC文件规范化工具（保持原采样率）")
    print("=" * 60)
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    print("规范化模式: 保持原有采样率和位深度")
    print("主要功能:")
    print("  - 修复文件头信息")
    print("  - 优化压缩算法")
    print("  - 统一编码参数")
    print("  - 清理多余数据流")
    print("  - 保留完整元数据")
    print("=" * 60)
    
    # 确认是否继续
    response = input("是否开始批量规范化？(y/N): ").strip().lower()
    if response not in ['y', 'yes', '是']:
        print("取消规范化")
        return
    
    try:
        # 创建规范化器
        normalizer = FlacNormalizer(
            input_dir=input_dir,
            output_dir=output_dir
        )
        
        # 开始批量规范化
        normalizer.normalize_directory(preserve_structure=True)
        
        print("\n🎉 批量规范化完成！")
        print(f"规范化后的文件保存在: {normalizer.output_dir}")
        print("\n💡 提示:")
        print("- 规范化后的文件保持原有音质参数")
        print("- 文件格式更加标准，兼容性更好")
        print("- 原始文件保持不变")
        print("- 可能会有轻微的文件大小优化")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断规范化")
    except Exception as e:
        print(f"\n❌ 规范化过程中出现错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()