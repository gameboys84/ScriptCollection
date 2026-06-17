#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
file_operations.py
示例：文件操作
演示常见的文件操作功能
"""

from __future__ import print_function
import os
import sys
import shutil
from datetime import datetime

try:
    from pathlib import Path
except ImportError:
    # Python 2 fallback - simple Path wrapper
    class Path(object):
        def __init__(self, path):
            self._path = str(path)

        @property
        def parent(self):
            return Path(os.path.dirname(self._path))

        def __div__(self, other):
            return Path(os.path.join(self._path, str(other)))

        def __truediv__(self, other):
            return Path(os.path.join(self._path, str(other)))

        def __str__(self):
            return self._path

        def exists(self):
            return os.path.exists(self._path)

        def is_dir(self):
            return os.path.isdir(self._path)

        def is_file(self):
            return os.path.isfile(self._path)

        def iterdir(self):
            if os.path.isdir(self._path):
                return [Path(os.path.join(self._path, f)) for f in os.listdir(self._path)]
            return []

        def mkdir(self, parents=False, exist_ok=False):
            if not self._path:
                return
            if os.path.exists(self._path) and exist_ok:
                return
            if parents:
                os.makedirs(self._path)
            else:
                os.mkdir(self._path)

        def resolve(self):
            return Path(os.path.abspath(self._path))

        @property
        def stem(self):
            return os.path.splitext(os.path.basename(self._path))[0]

        @property
        def name(self):
            return os.path.basename(self._path)

        @property
        def suffix(self):
            return os.path.splitext(self._path)[1]

        def stat(self):
            return os.stat(self._path)

        def read_text(self, encoding='utf-8'):
            with open(self._path, 'r') as f:
                return f.read()

        def write_text(self, content, encoding='utf-8'):
            import codecs
            with codecs.open(self._path, 'w', encoding=encoding) as f:
                f.write(content)

# 获取脚本所在目录
SCRIPT_DIR = Path(__file__).parent.resolve()


def create_test_directory():
    """
    创建测试目录

    Returns:
        测试目录的 Path 对象
    """
    test_dir = SCRIPT_DIR / 'test_output'
    if not test_dir.exists():
        test_dir.mkdir(parents=True, exist_ok=True)
        print("[创建] 测试目录: {}".format(test_dir))
    else:
        print("[已存在] 测试目录: {}".format(test_dir))
    return test_dir


def write_test_files(test_dir):
    """
    写入测试文件

    Args:
        test_dir: 测试目录路径

    Returns:
        第一个测试文件的 Path 对象
    """
    # 写入第一个文件
    file1_path = test_dir / 'test1.txt'
    file1_path.write_text(
        u"这是一个测试文件\n"
        u"第二行内容\n"
        u"第三行内容\n",
        encoding='utf-8'
    )
    print("[创建] 测试文件: test1.txt")

    return file1_path


def read_file(file_path):
    """
    读取文件内容

    Args:
        file_path: 文件路径

    Returns:
        文件内容字符串
    """
    print("\n--- 文件内容 ---")
    content = file_path.read_text(encoding='utf-8')
    print(content)
    print("--- 文件结束 ---")
    return content


def copy_file(src_path, dest_dir):
    """
    复制文件

    Args:
        src_path: 源文件路径
        dest_dir: 目标目录

    Returns:
        目标文件路径
    """
    dest_path = dest_dir / "copy_{}".format(src_path.name)
    shutil.copy2(str(src_path), str(dest_path))
    print("[复制] {} -> {}".format(src_path.name, dest_path.name))
    return dest_path


def list_directory(directory):
    """
    列出目录内容

    Args:
        directory: 目录路径
    """
    print("\n--- 目录内容 ---")
    for item in directory.iterdir():
        if item.is_file():
            size = item.stat().st_size
            print("  [文件] {} ({} 字节)".format(item.name, size))
        else:
            print("  [目录] {}".format(item.name))
    print("--- 目录结束 ---")


def main():
    """
    主函数

    Returns:
        退出码 (0 表示成功)
    """
    print("=" * 40)
    print("  文件操作示例")
    print("=" * 40)
    print()

    # 创建测试目录
    test_dir = create_test_directory()

    # 写入测试文件
    file1_path = write_test_files(test_dir)

    # 读取文件
    read_file(file1_path)

    # 复制文件
    copy_file(file1_path, test_dir)

    # 列出目录内容
    list_directory(test_dir)

    print("\n文件操作演示完成！")
    return 0


if __name__ == '__main__':
    sys.exit(main())
