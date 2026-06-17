#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
hello_world.py
示例：显示 Hello World
这是一个简单的 Python 脚本示例
"""

from __future__ import print_function
import os
import sys
import platform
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
            with open(self._path, 'w') as f:
                f.write(content)

        @staticmethod
        def cwd():
            return Path(os.getcwd())

# 获取脚本所在目录
SCRIPT_DIR = Path(__file__).parent.resolve()


def get_system_info():
    """
    获取系统信息

    Returns:
        包含系统信息的字典
    """
    return {
        'python_version': platform.python_version(),
        'system': platform.system(),
        'release': platform.release(),
        'machine': platform.machine(),
        'node': platform.node(),
    }


def main():
    """
    主函数

    Returns:
        退出码 (0 表示成功)
    """
    print()
    print("=" * 40)
    print("  Hello World!")
    print("=" * 40)
    print()

    # 显示系统信息
    info = get_system_info()
    print("系统信息:")
    print("  Python 版本: {}".format(info['python_version']))
    print("  操作系统: {}".format(info['system']))
    print("  发行版: {}".format(info['release']))
    print("  架构: {}".format(info['machine']))
    print("  主机名: {}".format(info['node']))
    print()

    # 显示时间和目录
    print("其他信息:")
    print("  当前时间: {}".format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    print("  当前目录: {}".format(Path.cwd()))
    print("  脚本目录: {}".format(SCRIPT_DIR))
    print()

    print("脚本执行完成！")
    return 0


if __name__ == '__main__':
    sys.exit(main())
