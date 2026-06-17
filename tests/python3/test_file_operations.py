#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_file_operations.py
file_operations.py 的单元测试
"""

from __future__ import print_function
import sys
import os
import shutil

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
            import codecs
            with codecs.open(self._path, 'r', encoding=encoding) as f:
                return f.read()

        def write_text(self, content, encoding='utf-8'):
            import codecs
            with codecs.open(self._path, 'w', encoding=encoding) as f:
                f.write(content)

# 将项目根目录添加到 Python 路径
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / 'examples' / 'python3'))

# Import the module directly
import file_operations


def test_create_test_directory():
    """测试 create_test_directory 函数"""
    test_dir = file_operations.create_test_directory()

    # 检查返回值是 Path 对象
    assert isinstance(test_dir, Path), "应返回 Path 对象"

    # 检查目录存在
    assert test_dir.exists(), "目录应存在"
    assert test_dir.is_dir(), "应是目录"

    print("ok create_test_directory 测试通过")
    return test_dir


def test_write_test_files():
    """测试 write_test_files 函数"""
    test_dir = file_operations.create_test_directory()
    file1_path = file_operations.write_test_files(test_dir)

    # 检查返回值是 Path 对象
    assert isinstance(file1_path, Path), "应返回 Path 对象"

    # 检查文件存在
    assert file1_path.exists(), "文件应存在"
    assert file1_path.is_file(), "应是文件"

    # 检查文件内容
    content = file1_path.read_text(encoding='utf-8')
    assert "测试文件" in content, "文件内容应包含'测试文件'"
    assert "第二行" in content, "文件内容应包含'第二行'"

    print("ok write_test_files 测试通过")
    return file1_path


def test_read_file():
    """测试 read_file 函数"""
    test_dir = file_operations.create_test_directory()
    file1_path = file_operations.write_test_files(test_dir)

    content = file_operations.read_file(file1_path)

    # 检查返回值是字符串
    assert isinstance(content, str), "应返回字符串"

    # 检查内容不为空
    assert len(content) > 0, "内容不应为空"

    print("ok read_file 测试通过")


def test_copy_file():
    """测试 copy_file 函数"""
    test_dir = file_operations.create_test_directory()
    file1_path = file_operations.write_test_files(test_dir)

    dest_path = file_operations.copy_file(file1_path, test_dir)

    # 检查返回值是 Path 对象
    assert isinstance(dest_path, Path), "应返回 Path 对象"

    # 检查目标文件存在
    assert dest_path.exists(), "目标文件应存在"

    # 检查内容一致
    src_content = file1_path.read_text(encoding='utf-8')
    dest_content = dest_path.read_text(encoding='utf-8')
    assert src_content == dest_content, "复制后的内容应一致"

    print("ok copy_file 测试通过")


def test_list_directory():
    """测试 list_directory 函数"""
    test_dir = file_operations.create_test_directory()
    file_operations.write_test_files(test_dir)

    # 检查函数不抛出异常
    file_operations.list_directory(test_dir)

    print("ok list_directory 测试通过")


def cleanup():
    """清理测试文件"""
    test_dir = PROJECT_ROOT / 'examples' / 'python3' / 'test_output'
    if test_dir.exists():
        shutil.rmtree(str(test_dir))


def run_all_tests():
    """运行所有测试"""
    tests = [
        test_create_test_directory,
        test_write_test_files,
        test_read_file,
        test_copy_file,
        test_list_directory,
    ]

    print("=" * 40)
    print("  运行 file_operations.py 测试")
    print("=" * 40)
    print()

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print("FAIL {} 失败: {}".format(test.__name__, e))
            failed += 1
        except Exception as e:
            print("ERROR {} 错误: {}".format(test.__name__, e))
            failed += 1

    # 清理
    cleanup()

    print()
    print("测试结果: {} 通过, {} 失败".format(passed, failed))

    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
