# AI 智能清理重复照片

一款基于图像感知哈希（Perceptual Hash）的智能重复照片清理工具，帮你快速找出并管理相册中的重复/相似图片。

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## 功能特性

- 🔍 **智能检测** - 使用 pHash 算法检测视觉相似的图片
- 📊 **相似度分析** - 显示图片相似度百分比
- 🗑️ **批量处理** - 支持预览后批量删除或移动到回收站
- 📁 **多格式支持** - 支持 JPG、PNG、BMP、GIF、WebP 等常见格式
- 🚀 **快速扫描** - 多线程并行处理，加速大规模照片库

## 安装

```bash
# 克隆项目
git clone https://github.com/dingshuai2026/ai-photo-cleaner.git
cd ai-photo-cleaner

# 安装依赖
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
python main.py /path/to/your/photos
```

### 交互模式

```bash
python main.py /path/to/photos --interactive
```

### 参数选项

| 参数 | 说明 |
|------|------|
| `--threshold` | 相似度阈值 (默认 90) |
| `--recursive` | 递归扫描子目录 |
| `--move-to` | 将重复图片移动到指定目录 |
| `--delete` | 直接删除（不移动到回收站） |

## 示例输出

```
🔍 扫描中: 1500 张图片
✅ 完成! 找到 23 组重复图片 (共 46 张)

组 1: 相似度 98%
  - /photos/vacation/IMG_001.jpg
  - /photos/vacation/IMG_001_copy.jpg
  
组 2: 相似度 95%
  - /photos/family/photo.jpg
  - /photos/backup/photo_backup.png
```

## 工作原理

1. **图像预处理** - 统一尺寸并转换为灰度
2. **计算哈希** - 使用 pHash 生成感知哈希
3. **汉明距离** - 计算哈希之间的差异度
4. **相似度判定** - 根据阈值判断是否重复

## 技术栈

- Python 3.8+
- Pillow - 图像处理
- imagehash - 感知哈希计算
- tqdm - 进度条

## 许可证

MIT License

---

⭐ 如果对你有帮助，欢迎 Star！
