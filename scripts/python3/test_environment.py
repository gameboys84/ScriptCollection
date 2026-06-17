#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
环境测试脚本
描述: 测试统一运行环境的编码和国际化支持
作者: ScriptCollection Team
创建日期: 2026-06-17
"""

from __future__ import print_function
import sys
import os
import platform

# Windows 平台编码设置
if sys.platform == 'win32':
    try:
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except (AttributeError, ImportError):
        pass


def test_basic_output():
    """测试基本输出"""
    print("=" * 50)
    print("基本输出测试")
    print("=" * 50)

    # 英文
    print("Hello, World!")

    # 中文
    print(u"你好，世界！")

    # 混合
    print(u"Python 版本: {0}".format(platform.python_version()))
    print(u"操作系统: {0} {1}".format(platform.system(), platform.version()))
    print(u"编码: {0}".format(sys.stdout.encoding if hasattr(sys.stdout, 'encoding') else 'N/A'))

    return True


def test_unicode_support():
    """测试 Unicode 支持"""
    print("\n" + "=" * 50)
    print("Unicode 支持测试")
    print("=" * 50)

    # 各种 Unicode 字符
    test_strings = [
        u"中文测试",
        u"日本語テスト",
        u"한국어 테스트",
        u"Ελληνικά",
        u"العربية",
        u"🎉 Emoji 测试 🚀",
        u"特殊字符: àáâãäåæçèéêë",
    ]

    for s in test_strings:
        print("  {0}".format(s))

    return True


def test_file_operations():
    """测试文件操作"""
    print("\n" + "=" * 50)
    print("文件操作测试")
    print("=" * 50)

    # 获取项目根目录（从 scripts/python3/ 向上两级）
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    print(u"项目根目录: {0}".format(project_root))

    # 检查目录存在
    dirs_to_check = [
        'scripts',
        'tests',
        'config',
        'tools',
        'docs',
        'examples'
    ]

    for d in dirs_to_check:
        dir_path = os.path.join(project_root, d)
        exists = os.path.exists(dir_path)
        status = u"✓" if exists else u"✗"
        print("  {0} {1}".format(status, d))

    return True


def main():
    """主函数"""
    print("\n" + "=" * 50)
    print("ScriptCollection 环境测试")
    print("=" * 50)

    tests = [
        ("基本输出", test_basic_output),
        ("Unicode 支持", test_unicode_support),
        ("文件操作", test_file_operations),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print("\n测试失败: {0}".format(str(e)))
            results.append((name, False))

    # 打印总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)

    total = len(results)
    passed = sum(1 for _, r in results if r)

    for name, result in results:
        status = u"✓ 通过" if result else u"✗ 失败"
        print("  {0}: {1}".format(status, name))

    print("\n总计: {0}/{1} 通过".format(passed, total))

    return 0 if passed == total else 1


if __name__ == '__main__':
    sys.exit(main())
