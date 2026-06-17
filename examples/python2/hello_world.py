#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
hello_world.py
示例：显示 Hello World
这是一个简单的 Python 2 脚本示例
"""

from __future__ import print_function
import os
import sys
import platform
from datetime import datetime

# 获取脚本所在目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def get_system_info():
    """获取系统信息"""
    info = {
        'python_version': platform.python_version(),
        'system': platform.system(),
        'release': platform.release(),
        'machine': platform.machine(),
        'node': platform.node(),
    }
    return info


def main():
    """主函数"""
    print("")
    print("=" * 40)
    print("  Hello World! (Python 2)")
    print("=" * 40)
    print("")

    # 显示系统信息
    info = get_system_info()
    print("系统信息:")
    print("  Python 版本: {0}".format(info['python_version']))
    print("  操作系统: {0}".format(info['system']))
    print("  发行版: {0}".format(info['release']))
    print("  架构: {0}".format(info['machine']))
    print("  主机名: {0}".format(info['node']))
    print("")

    # 显示时间和目录
    print("其他信息:")
    print("  当前时间: {0}".format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    print("  当前目录: {0}".format(os.getcwd()))
    print("  脚本目录: {0}".format(SCRIPT_DIR))
    print("")

    print("脚本执行完成！")
    return 0


if __name__ == '__main__':
    sys.exit(main())
