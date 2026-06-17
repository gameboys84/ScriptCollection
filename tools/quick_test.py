#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ScriptCollection 一键测试脚本
快速验证所有功能是否正常

兼容 Python 2.7 和 Python 3.x
在 Python 2.7 环境下会自动检测并使用 Python 3

使用方法:
    python tools/quick_test.py          # 使用默认 Python
    python3 tools/quick_test.py         # 使用 Python 3
"""

from __future__ import print_function
import subprocess
import sys
import os

# Python 2/3 兼容性
PY2 = sys.version_info[0] == 2

# Fix encoding for Windows
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    if PY2:
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout)
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr)
    else:
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')

def safe_format(template, *args, **kwargs):
    """Python 2/3 兼容的字符串格式化"""
    try:
        if PY2:
            # Python 2: 使用 % 格式化
            if args:
                return template % args
            elif kwargs:
                return template % kwargs
            return template
        else:
            # Python 3: 使用 format
            if args:
                return template.format(*args)
            elif kwargs:
                return template.format(**kwargs)
            return template
    except Exception:
        return template

def run_command(cmd, description):
    """运行命令并显示结果"""
    print(safe_format("\n%s", "=" * 60))
    print(safe_format("[TEST] %s", description))
    print(safe_format("[CMD] %s", " ".join(cmd)))
    print(safe_format("%s", "=" * 60))

    try:
        # Python 2/3 兼容的 subprocess 调用
        kwargs = {
            'stdout': subprocess.PIPE,
            'stderr': subprocess.PIPE,
        }
        if not PY2:
            kwargs['text'] = True
            kwargs['encoding'] = 'utf-8'
            kwargs['errors'] = 'replace'

        proc = subprocess.Popen(cmd, **kwargs)
        stdout, stderr = proc.communicate()

        # 解码输出
        if PY2:
            stdout = stdout.decode('utf-8', errors='replace') if stdout else ''
            stderr = stderr.decode('utf-8', errors='replace') if stderr else ''
        result = type('Result', (), {
            'returncode': proc.returncode,
            'stdout': stdout,
            'stderr': stderr
        })()

        if result.returncode == 0:
            print("[PASS]")
            if result.stdout:
                # 安全打印输出
                try:
                    print(result.stdout[:500])
                except UnicodeDecodeError:
                    print(result.stdout[:500].decode('utf-8', errors='replace'))
            return True
        else:
            print("[FAIL]")
            if result.stderr:
                try:
                    print(result.stderr[:500])
                except UnicodeDecodeError:
                    print(result.stderr[:500].decode('utf-8', errors='replace'))
            return False
    except Exception as e:
        print(safe_format("[ERROR] %s", str(e)))
        return False

def main():
    """运行所有测试"""
    print("ScriptCollection Quick Test")
    print("=" * 60)

    # 切换到项目目录（从 tools/ 返回上级）
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(project_root)

    # 检测 Python 命令 - 优先使用 Python 3
    if PY2:
        # Python 2 环境下，尝试使用 python3
        try:
            subprocess.Popen(['python3', '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE).communicate()
            python_cmd = 'python3'
        except (OSError, IOError):
            python_cmd = 'python'
    else:
        python_cmd = 'python3'

    tests = [
        ([python_cmd, 'tools/run_script.py', 'scripts/python3/hello.py'], 'Run Script'),
        ([python_cmd, 'tools/test_runner.py'], 'Test Runner'),
        ([python_cmd, 'tools/doc_generator.py'], 'Doc Generator'),
        ([python_cmd, 'tools/init_env.py', '--check'], 'Env Check'),
        ([python_cmd, 'tools/run_script.py', '--list'], 'List Scripts'),
    ]

    results = []
    for cmd, desc in tests:
        results.append(run_command(cmd, desc))

    # 显示总结
    print(safe_format("\n%s", "=" * 60))
    print("SUMMARY")
    print(safe_format("%s", "=" * 60))
    print(safe_format("Total: %d", len(results)))
    print(safe_format("Passed: %d", sum(results)))
    print(safe_format("Failed: %d", len(results) - sum(results)))

    if all(results):
        print("\n[SUCCESS] All tests passed!")
        return 0
    else:
        print("\n[FAILED] Some tests failed")
        return 1

if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as e:
        print("Fatal Error: %s" % str(e))
        sys.exit(1)

