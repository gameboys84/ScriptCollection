#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
test_hello_world.py
hello_world.py 的单元测试 (Python 2 版本)
"""

from __future__ import print_function
import sys
import os

# 将项目根目录添加到 Python 路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'examples', 'python2'))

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
        assert key in info, "系统信息应包含 {0}".format(key)

    # 检查值不为空
    for key, value in info.items():
        assert value, "{0} 不应为空".format(key)

    print("✓ get_system_info 测试通过")


def test_main():
    """测试 main 函数"""
    # 检查 main 函数返回 0
    result = hello_world.main()
    assert result == 0, "main 函数应返回 0"

    print("✓ main 函数测试通过")


def test_script_exists():
    """测试脚本文件存在"""
    script_path = os.path.join(PROJECT_ROOT, 'examples', 'python2', 'hello_world.py')
    assert os.path.exists(script_path), "脚本文件应存在: {0}".format(script_path)

    print("✓ 脚本文件存在测试通过")


def run_all_tests():
    """运行所有测试"""
    tests = [
        test_script_exists,
        test_get_system_info,
        test_main,
    ]

    print("=" * 40)
    print("  运行 hello_world.py 测试 (Python 2)")
    print("=" * 40)
    print("")

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print("✗ {0} 失败: {1}".format(test.__name__, e))
            failed += 1
        except Exception as e:
            print("✗ {0} 错误: {1}".format(test.__name__, e))
            failed += 1

    print("")
    print("测试结果: {0} 通过, {1} 失败".format(passed, failed))

    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(run_all_tests())
