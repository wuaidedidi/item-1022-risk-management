#!/usr/bin/env python3
"""
项目打包脚本
将项目打包为 label-1022.zip，排除不必要的文件，输出到 ../交付产物/ 目录
"""

import os
import zipfile
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# 输出目录和文件名
OUTPUT_DIR = PROJECT_ROOT.parent / "交付产物"
OUTPUT_FILE = OUTPUT_DIR / "label-1022.zip"

# 要排除的目录
EXCLUDE_DIRS = {
    'node_modules',
    'venv',
    '.venv',
    '__pycache__',
    '.git',
    '.idea',
    '.vscode',
    'dist',
    'build',
    '.next',
    'coverage',
    '.pytest_cache',
    '.mypy_cache',
    'eggs',
    '.tox',
    '.nox',
    '.agent',
    'docs',
    '.playwright-mcp',
    '.gemini',
}

# 要排除的文件名（精确匹配）
EXCLUDE_FILES = {
    'result.md',
    'rule.md',
    'Rule.md',
    'ErrorRule.md',
    'CLAUDE.md',
    '项目轨迹.md',
    '轨迹.md',
    '.DS_Store',
    '.gitignore',
    '.env',
    '.env.local',
    'Thumbs.db',
    'desktop.ini',
}

# 要排除的文件扩展名
EXCLUDE_EXTENSIONS = {
    '.pyc', '.pyo', '.log', '.egg-info',
}

# 要排除的文件名模式（前缀/后缀）
EXCLUDE_PATTERNS_STARTSWITH = ('.',)  # 隐藏文件


def should_exclude(path: Path) -> bool:
    """判断路径是否应该被排除"""
    rel = path.relative_to(PROJECT_ROOT)

    # 检查路径中是否包含需要排除的目录
    for part in rel.parts:
        if part in EXCLUDE_DIRS:
            return True

    # 检查文件
    if path.is_file():
        name = path.name
        # 精确匹配文件名
        if name in EXCLUDE_FILES:
            return True
        # 排除特定扩展名
        if path.suffix in EXCLUDE_EXTENSIONS:
            return True
        # 排除 pack.py 自身和旧的打包产物
        if name == 'pack.py':
            return True
        if name.endswith('.zip'):
            return True

    return False


def create_zip():
    """创建压缩包"""
    # 确保输出目录存在
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 删除已存在的压缩包
    if OUTPUT_FILE.exists():
        OUTPUT_FILE.unlink()

    files_added = 0
    total_size = 0

    with zipfile.ZipFile(OUTPUT_FILE, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in sorted(PROJECT_ROOT.rglob('*')):
            if should_exclude(file_path):
                continue

            if file_path.is_file():
                rel_path = file_path.relative_to(PROJECT_ROOT)
                zipf.write(file_path, rel_path)
                files_added += 1
                total_size += file_path.stat().st_size

    # 输出统计信息
    zip_size = OUTPUT_FILE.stat().st_size
    print(f"✅ 打包完成: {OUTPUT_FILE}")
    print(f"   文件数量: {files_added}")
    print(f"   原始大小: {total_size / 1024 / 1024:.2f} MB")
    print(f"   压缩大小: {zip_size / 1024 / 1024:.2f} MB")
    if total_size > 0:
        print(f"   压缩率: {(1 - zip_size / total_size) * 100:.1f}%")


if __name__ == '__main__':
    create_zip()
