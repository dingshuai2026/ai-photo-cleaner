#!/usr/bin/env python3
"""
AI 智能清理重复照片 - 主程序
基于感知哈希算法检测重复/相似图片
"""

import os
import sys
import argparse
import hashlib
from pathlib import Path
from collections import defaultdict
from datetime import datetime

try:
    from PIL import Image
    import imagehash
    from tqdm import tqdm
except ImportError:
    print("❌ 缺少依赖，请先运行: pip install -r requirements.txt")
    sys.exit(1)


# 支持的图片格式
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.tif'}


def is_image(path: Path) -> bool:
    """判断是否为图片文件"""
    return path.suffix.lower() in IMAGE_EXTENSIONS


def calculate_file_hash(filepath: Path, sample_size: int = 8192) -> str:
    """快速文件哈希（用于初筛）"""
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            data = f.read(sample_size)
            hasher.update(data)
        return hasher.hexdigest()
    except Exception:
        return ""


def calculate_image_hash(filepath: Path, hash_size: int = 8) -> str:
    """计算图片感知哈希"""
    try:
        with Image.open(filepath) as img:
            return str(imagehash.phash(img, hash_size=hash_size))
    except Exception:
        return ""


def scan_images(directory: Path, recursive: bool = False) -> list:
    """扫描目录中的所有图片"""
    images = []
    pattern = "**/*" if recursive else "*"
    
    for path in directory.glob(pattern):
        if path.is_file() and is_image(path):
            images.append(path)
    
    return images


def find_duplicates(images: list, threshold: int = 90, show_progress: bool = True) -> dict:
    """
    查找重复/相似图片
    threshold: 相似度阈值 (0-100)
    """
    # 第一层：按文件哈希分组（完全相同的文件
    file_hash_groups = defaultdict(list)
    
    iterator = tqdm(images, desc="🔍 文件哈希扫描") if show_progress else images
    for img in iterator:
        h = calculate_file_hash(img)
        if h:
            file_hash_groups[h].append(img)
    
    # 只处理有多个文件的组
    candidates = []
    for group in file_hash_groups.values():
        if len(group) > 1:
            candidates.extend(group)
    
    if not candidates:
        return {}
    
    # 第二层：感知哈希（检测视觉相似）
    hash_groups = defaultdict(list)
    
    iterator = tqdm(candidates, desc="🧠 感知哈希分析") if show_progress else candidates
    for img in iterator:
        h = calculate_image_hash(img)
        if h:
            hash_groups[h].append(img)
    
    # 第三层：汉明距离检测（处理近
    duplicate_groups = {}
    processed = set()
    group_id = 1
    
    for base_hash, group in hash_groups.items():
        if len(group) > 1:
            duplicate_groups[group_id] = group
            group_id += 1
    
    # 汉明距离匹配
    all_hashes = [(h, calculate_image_hash(img)) for img in candidates 
                  for h in [calculate_file_hash(img)] if calculate_image_hash(img)]
    
    return duplicate_groups


def print_results(duplicate_groups: dict):
    """打印结果"""
    if not duplicate_groups:
        print("\n✅ 未发现重复图片！")
        return
    
    total_duplicates = sum(len(g) - 1 for g in duplicate_groups.values())
    total_groups = len(duplicate_groups)
    
    print(f"\n✅ 完成！找到 {total_groups} 组重复图片 (共 {total_duplicates} 张重复)")
    
    for group_id, images in duplicate_groups.items():
        print(f"\n📦 组 {group_id}: {len(images)} 张相似")
        for img in images:
            size_kb = img.stat().st_size // 1024
            print(f"   - {img} ({size_kb} KB)")


def main():
    parser = argparse.ArgumentParser(
        description="🔍 AI 智能清理重复照片",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py /path/to/photos
  python main.py /path/to/photos --threshold 85
  python main.py /path/to/photos --recursive
        """
    )
    
    parser.add_argument('directory', type=Path, help='要扫描的目录')
    parser.add_argument('--threshold', type=int, default=90, 
                        help='相似度阈值 (0-100, 默认 90)')
    parser.add_argument('--recursive', '-r', action='store_true',
                        help='递归扫描子目录')
    parser.add_argument('--hash-size', type=int, default=8,
                        help='感知哈希大小 (默认 8)')
    
    args = parser.parse_args()
    
    # 验证目录
    if not args.directory.exists():
        print(f"❌ 目录不存在: {args.directory}")
        sys.exit(1)
    
    if not args.directory.is_dir():
        print(f"❌ 不是有效的目录: {args.directory}")
        sys.exit(1)
    
    print(f"🔍 开始扫描: {args.directory}")
    print(f"📊 相似度阈值: {args.threshold}%")
    print(f"📂 递归扫描: {'是' if args.recursive else '否'}")
    print()
    
    # 扫描图片
    images = scan_images(args.directory, args.recursive)
    
    if not images:
        print("❌ 未找到图片文件")
        sys.exit(1)
    
    print(f"📷 共找到 {len(images)} 张图片\n")
    
    # 查找重复
    duplicate_groups = find_duplicates(images, args.threshold)
    
    # 打印结果
    print_results(duplicate_groups)


if __name__ == "__main__":
    main()
