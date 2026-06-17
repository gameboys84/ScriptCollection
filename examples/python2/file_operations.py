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

# 获取脚本所在目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def create_test_directory():
    """创建测试目录"""
    test_dir = os.path.join(SCRIPT_DIR, 'test_output')
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
        print("[创建] 测试目录: {0}".format(test_dir))
    else:
        print("[已存在] 测试目录: {0}".format(test_dir))
    return test_dir


def write_test_files(test_dir):
    """写入测试文件"""
    # 写入第一个文件
    file1_path = os.path.join(test_dir, 'test1.txt')
    with open(file1_path, 'w') as f:
        f.write("这是一个测试文件\n")
        f.write("第二行内容\n")
        f.write("第三行内容\n")
    print("[创建] 测试文件: test1.txt")

    return file1_path


def read_file(file_path):
    """读取文件内容"""
    print("\n--- 文件内容 ---")
    with open(file_path, 'r') as f:
        content = f.read()
        print(content)
    print("--- 文件结束 ---")


def copy_file(src_path, dest_dir):
    """复制文件"""
    file_name = os.path.basename(src_path)
    dest_path = os.path.join(dest_dir, 'copy_' + file_name)
    shutil.copy2(src_path, dest_path)
    print("[复制] {0} -> copy_{1}".format(file_name, file_name))
    return dest_path


def list_directory(directory):
    """列出目录内容"""
    print("\n--- 目录内容 ---")
    for item in os.listdir(directory):
        item_path = os.path.join(directory, item)
        if os.path.isfile(item_path):
            size = os.path.getsize(item_path)
            print("  [文件] {0} ({1} 字节)".format(item, size))
        else:
            print("  [目录] {0}".format(item))
    print("--- 目录结束 ---")


def main():
    """主函数"""
    print("=" * 40)
    print("  文件操作示例 (Python 2)")
    print("=" * 40)
    print("")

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
