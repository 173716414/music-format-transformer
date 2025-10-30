# FLAC文件规范化工具

这个工具包含两种模式来处理FLAC文件：**格式转换**和**文件规范化**。

## 功能特点

### 格式转换模式
- 🎵 自动检测需要转换的FLAC文件
- 🔄 批量转换为44.1kHz/16bit格式
- 📁 保持原有目录结构
- 🏷️ 保留音乐元数据（标题、艺术家、专辑等）
- 📊 显示转换进度和统计信息
- 💾 显著减小文件大小（通常减少60-70%）

### 文件规范化模式
- 🔧 保持原有采样率和位深度
- 📝 修复文件头信息和编码问题
- 🗜️ 优化压缩算法，提升兼容性
- 🧹 清理多余的数据流
- 📊 统一编码参数
- 🏷️ 完整保留所有元数据

## 系统要求

- Python 3.6+
- FFmpeg（用于音频转换）

### 安装FFmpeg

**macOS (使用Homebrew):**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**Windows:**
下载FFmpeg并添加到系统PATH中

## 使用方法

### 1. 分析FLAC文件

首先分析现有的FLAC文件，了解哪些需要处理：

```bash
python3 analyze_flac.py
```

### 2. 格式转换模式（降低采样率）

适用于随身听等设备，将高采样率文件转换为标准格式：

```bash
# 转换单个目录
python3 flac_converter.py "/path/to/music/folder" -o "/path/to/output"

# 批量转换所有文件
python3 batch_convert.py

# 自定义采样率和位深度
python3 flac_converter.py ~/Desktop/music -r 48000 -b 24
```

### 3. 文件规范化模式（保持原采样率）

适用于修复文件问题，保持原有音质：

```bash
# 规范化单个目录
python3 flac_normalizer.py "/path/to/music/folder" -o "/path/to/output"

# 批量规范化所有文件
python3 batch_normalize.py

# 不保持目录结构
python3 flac_normalizer.py ~/Desktop/music --no-structure
```

### 4. 查看帮助

```bash
python3 flac_converter.py --help
python3 flac_normalizer.py --help
```

## 处理效果

### 格式转换效果
- **原格式**: 96kHz/24bit FLAC (约80-120MB/首)
- **转换后**: 44.1kHz/16bit FLAC (约15-30MB/首)
- **质量**: CD音质，适合随身听播放
- **兼容性**: 支持绝大多数便携式音频设备

### 文件规范化效果
- **原格式**: 保持不变（如96kHz/24bit）
- **规范化后**: 相同格式，但文件结构更标准
- **质量**: 完全保持原有音质
- **兼容性**: 提升播放器兼容性，修复潜在问题

## 文件说明

- `analyze_flac.py` - 分析FLAC文件的音频参数
- `flac_converter.py` - 核心转换工具（降采样率）
- `batch_convert.py` - 一键批量转换脚本
- `flac_normalizer.py` - 核心规范化工具（保持原参数）
- `batch_normalize.py` - 一键批量规范化脚本

## 注意事项

1. 所有处理过程都不会修改原始文件
2. 处理后的文件保存在指定的输出目录
3. 建议在处理前备份重要文件
4. 处理过程可能需要较长时间，取决于文件数量和大小
5. 格式转换会降低文件大小，规范化通常保持相似大小
6. 选择合适的模式：随身听使用转换模式，高保真设备使用规范化模式

## 示例输出

```
🎵 FLAC文件规范化工具
============================================================
输入目录: ~/Desktop/music
输出目录: ~/Desktop/music_converted
目标格式: 44100Hz/16bit
============================================================

[1/54] 处理: Sasablue - 彩色翅膀·2022.flac
  🔄 转换中...
     原格式: 96000Hz/24bit
     目标格式: 44100Hz/16bit
  ✅ 转换完成（包含元数据）
     大小变化: 48.0MB → 15.4MB (-67.9%)

============================================================
📊 转换摘要
============================================================
总文件数: 54
转换文件数: 52
跳过文件数: 2
失败文件数: 0

总大小变化:
  转换前: 4,832.1 MB
  转换后: 1,544.7 MB
  变化: -68.0%