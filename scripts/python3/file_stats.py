#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Count files and calculate total size in a directory
创建时间: 2026-06-17 15:30:23
Python 版本: 3.x

Usage:
    python file_stats.py [directory]

Example:
    python file_stats.py .
    python file_stats.py /path/to/directory
"""

from __future__ import print_function
import os
import sys

try:
    from pathlib import Path
except ImportError:
    # Python 2 fallback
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

# 获取脚本所在目录
SCRIPT_DIR = Path(__file__).parent.resolve()


def format_size(size_bytes):
    """Format bytes to human readable size"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return "{:.2f} {}".format(size_bytes, unit)
        size_bytes /= 1024.0
    return "{:.2f} PB".format(size_bytes)


def count_files(directory):
    """
    Count files and calculate total size in a directory

    Args:
        directory: Path to directory

    Returns:
        Tuple of (file_count, total_size, dir_count)
    """
    file_count = 0
    dir_count = 0
    total_size = 0

    for item in directory.iterdir():
        if item.is_file():
            file_count += 1
            try:
                total_size += item.stat().st_size
            except (OSError, IOError):
                pass
        elif item.is_dir():
            dir_count += 1
            # Recursively count subdirectories
            sub_files, sub_size, sub_dirs = count_files(item)
            file_count += sub_files
            total_size += sub_size
            dir_count += sub_dirs

    return file_count, total_size, dir_count


def main():
    """
    Main function

    Returns:
        Exit code (0 for success)
    """
    # Get target directory from command line or use current directory
    if len(sys.argv) > 1:
        target_dir = Path(sys.argv[1])
    else:
        target_dir = Path('.')

    # Resolve to absolute path
    target_dir = target_dir.resolve()

    if not target_dir.exists():
        print("Error: Directory does not exist: {}".format(target_dir))
        return 1

    if not target_dir.is_dir():
        print("Error: Not a directory: {}".format(target_dir))
        return 1

    print("=" * 60)
    print("Directory Statistics")
    print("=" * 60)
    print("Target: {}".format(target_dir))
    print("-" * 60)

    # Count files and calculate size
    file_count, total_size, dir_count = count_files(target_dir)

    print("Files:       {}".format(file_count))
    print("Directories: {}".format(dir_count))
    print("Total size:  {}".format(format_size(total_size)))
    print("=" * 60)

    return 0


if __name__ == '__main__':
    sys.exit(main())
