#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_hello_world.py
hello_world.py 的单元测试
"""

from __future__ import print_function
import sys
import os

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
import hello_world


def test_get_system_info():
    """测试 get_system_info 函数"""
    info = hello_world.get_system_info()

    # 检查返回值是字典
    assert isinstance(info, dict), "get_system_info 应返回字典"

    # 检查包含必要的键
    required_keys = ['python_version', 'system', 'release', 'machine', 'node']
    for key in required_keys:
        assert key in info, "系统信息应包含 {}".format(key)

    # 检查值不为空
    for key, value in info.items():
        assert value, "{} 不应为空".format(key)

    print("ok get_system_info 测试通过")


def test_main():
    """测试 main 函数"""
    # 检查 main 函数返回 0
    result = hello_world.main()
    assert result == 0, "main 函数应返回 0"

    print("ok main 函数测试通过")


def test_script_exists():
    """测试脚本文件存在"""
    script_path = PROJECT_ROOT / 'examples' / 'python3' / 'hello_world.py'
    assert script_path.exists(), "脚本文件应存在: {}".format(script_path)

    print("ok 脚本文件存在测试通过")


def run_all_tests():
    """运行所有测试"""
    tests = [
        test_script_exists,
        test_get_system_info,
        test_main,
    ]

    print("=" * 40)
    print("  运行 hello_world.py 测试")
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

    print()
    print("测试结果: {} 通过, {} 失败".format(passed, failed))

    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
