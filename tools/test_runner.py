#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ScriptCollection 统一测试运行器

支持 Batch、Shell、Python2、Python3 脚本的自动化测试
"""

from __future__ import print_function
import os
import sys
import json
import subprocess
import argparse
import time

# Fix encoding for Windows console - 解决 Windows cmd 下中文输出乱码问题
if sys.platform == 'win32':
    import codecs
    # Python 2 的 sys.stdout 是 file 对象，没有 buffer 属性，使用 codecs 包装
    # Python 3 的 sys.stdout 有 buffer 属性，使用 io.TextIOWrapper
    try:
        # Python 3
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except AttributeError:
        # Python 2
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout)
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr)
    # 设置环境变量，确保子进程也使用 UTF-8
    os.environ['PYTHONIOENCODING'] = 'utf-8'

try:
    from pathlib import Path
except ImportError:
    # Python 2 fallback - use os.path instead
    class Path(object):
        """Simple Path wrapper for Python 2"""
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

        def glob(self, pattern):
            import glob as glob_module
            return [Path(p) for p in glob_module.glob(os.path.join(self._path, pattern))]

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

        def __repr__(self):
            return "Path('{}')".format(self._path)

# Type aliases for compatibility
Dict = dict
List = list
Optional = None
Tuple = tuple

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "settings.json"

# 加载配置
def load_config():
    """加载项目配置"""
    if sys.version_info[0] >= 3:
        with open(str(CONFIG_PATH), 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        with open(str(CONFIG_PATH), 'r') as f:
            return json.load(f)

def discover_scripts(script_type=None):
    """
    发现项目中的所有脚本

    Args:
        script_type: 可选，指定脚本类型 (batch/shell/python2/python3)

    Returns:
        按类型分类的脚本路径字典
    """
    config = load_config()
    scripts_dir = PROJECT_ROOT / config["directories"]["scripts"]

    scripts = {}

    types_to_scan = [script_type] if script_type else config["script_types"].keys()

    for stype in types_to_scan:
        if stype not in config["script_types"]:
            print(u"⚠️  未知脚本类型: {}".format(stype))
            continue

        type_dir = scripts_dir / stype
        if not type_dir.exists():
            scripts[stype] = []
            continue

        extensions = config["script_types"][stype]["extensions"]
        type_scripts = []

        for ext in extensions:
            type_scripts.extend(type_dir.glob("*{}".format(ext)))

        scripts[stype] = sorted(type_scripts)

    return scripts

def run_python_test(script_path, test_path=None, stype='python3'):
    """
    运行 Python 脚本测试

    Args:
        script_path: 脚本路径
        test_path: 可选的测试文件路径
        stype: 脚本类型 ('python2' 或 'python3')

    Returns:
        (是否成功, 输出信息, 执行时间)
    """
    start_time = time.time()

    try:
        # 根据脚本类型选择 Python 版本
        if stype == 'python2':
            # Python 2 脚本使用 python 命令
            python_cmd = 'python'
        else:
            # Python 3 脚本使用当前 Python
            python_cmd = sys.executable

        # Python 2/3 compatible subprocess call
        kwargs = {
            'stdout': subprocess.PIPE,
            'stderr': subprocess.PIPE,
            'cwd': str(PROJECT_ROOT)
        }
        # text parameter is Python 3.7+, use universal_newlines for compatibility
        if sys.version_info[0] >= 3:
            kwargs['text'] = True
            # Fix encoding for Windows
            if sys.platform == 'win32':
                kwargs['encoding'] = 'utf-8'
                kwargs['errors'] = 'replace'

        # 如果有专用测试文件，运行测试
        if test_path and test_path.exists():
            proc = subprocess.Popen([python_cmd, str(test_path)], **kwargs)
        else:
            # 直接运行脚本检查语法和基本执行
            proc = subprocess.Popen([python_cmd, str(script_path)], **kwargs)

        try:
            stdout, stderr = proc.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            elapsed = time.time() - start_time
            return False, u"⏱️  测试超时（超过30秒）", elapsed

        # Create a result-like object
        class Result(object):
            def __init__(self, returncode, stdout, stderr):
                self.returncode = returncode
                self.stdout = stdout.decode('utf-8', errors='replace') if isinstance(stdout, bytes) else stdout
                self.stderr = stderr.decode('utf-8', errors='replace') if isinstance(stderr, bytes) else stderr

        result = Result(proc.returncode, stdout, stderr)

        elapsed = time.time() - start_time

        if result.returncode == 0:
            return True, result.stdout, elapsed
        else:
            return False, result.stderr, elapsed

    except Exception as e:
        elapsed = time.time() - start_time
        return False, str(e), elapsed

def run_shell_test(script_path, test_path=None):
    """
    运行 Shell 脚本测试

    Args:
        script_path: 脚本路径
        test_path: 可选的测试文件路径

    Returns:
        (是否成功, 输出信息, 执行时间)
    """
    start_time = time.time()

    try:
        # Windows 环境下尝试 Git Bash 或 WSL
        bash_commands = [
            ["bash", str(script_path)],
            ["sh", str(script_path)],
        ]

        # 如果有测试文件，优先运行测试
        if test_path and test_path.exists():
            bash_commands = [
                ["bash", str(test_path)],
                ["sh", str(test_path)],
            ]

        result = None
        for cmd in bash_commands:
            try:
                kwargs = {
                    'stdout': subprocess.PIPE,
                    'stderr': subprocess.PIPE,
                    'cwd': str(PROJECT_ROOT)
                }
                if sys.version_info[0] >= 3:
                    kwargs['text'] = True
                    # Fix encoding for Windows
                    if sys.platform == 'win32':
                        kwargs['encoding'] = 'utf-8'
                        kwargs['errors'] = 'replace'

                proc = subprocess.Popen(cmd, **kwargs)
                try:
                    stdout, stderr = proc.communicate(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                    elapsed = time.time() - start_time
                    return False, u"⏱️  测试超时", elapsed

                class Result(object):
                    def __init__(self, returncode, stdout, stderr):
                        self.returncode = returncode
                        self.stdout = stdout.decode('utf-8', errors='replace') if isinstance(stdout, bytes) else stdout
                        self.stderr = stderr.decode('utf-8', errors='replace') if isinstance(stderr, bytes) else stderr

                result = Result(proc.returncode, stdout, stderr)
                if result.returncode == 0:
                    break
            except FileNotFoundError:
                continue

        elapsed = time.time() - start_time

        if result is None:
            return False, u"❌ 未找到可用的 Shell 解释器（bash/sh）", elapsed

        if result.returncode == 0:
            return True, result.stdout, elapsed
        else:
            return False, result.stderr, elapsed

    except Exception as e:
        elapsed = time.time() - start_time
        return False, str(e), elapsed

def run_batch_test(script_path, test_path=None):
    """
    运行 Batch 脚本测试

    Args:
        script_path: 脚本路径
        test_path: 可选的测试文件路径

    Returns:
        (是否成功, 输出信息, 执行时间)
    """
    start_time = time.time()

    try:
        # 确定要运行的脚本
        run_script = test_path if (test_path and test_path.exists()) else script_path

        # Windows 环境下运行
        kwargs = {
            'stdout': subprocess.PIPE,
            'stderr': subprocess.PIPE,
            'cwd': str(PROJECT_ROOT)
        }
        if sys.version_info[0] >= 3:
            kwargs['text'] = True
            # Fix encoding for Windows
            if sys.platform == 'win32':
                kwargs['encoding'] = 'utf-8'
                kwargs['errors'] = 'replace'

        proc = subprocess.Popen(['cmd', '/c', str(run_script)], **kwargs)
        try:
            stdout, stderr = proc.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            elapsed = time.time() - start_time
            return False, u"⏱️  测试超时", elapsed

        class Result(object):
            def __init__(self, returncode, stdout, stderr):
                self.returncode = returncode
                self.stdout = stdout.decode('utf-8', errors='replace') if isinstance(stdout, bytes) else stdout
                self.stderr = stderr.decode('utf-8', errors='replace') if isinstance(stderr, bytes) else stderr

        result = Result(proc.returncode, stdout, stderr)

        elapsed = time.time() - start_time

        if result.returncode == 0:
            return True, result.stdout, elapsed
        else:
            return False, result.stderr, elapsed

    except Exception as e:
        elapsed = time.time() - start_time
        return False, str(e), elapsed

def find_test_file(script_path, script_type):
    """
    查找脚本对应的测试文件

    Args:
        script_path: 脚本路径
        script_type: 脚本类型

    Returns:
        测试文件路径，如果不存在则返回 None
    """
    config = load_config()
    tests_dir = PROJECT_ROOT / config["directories"]["tests"] / script_type

    # 测试文件命名约定: test_<script_name>.py 或 <script_name>_test.py
    script_stem = script_path.stem

    possible_names = [
        "test_{}".format(script_path.name),
        "{}_test{}".format(script_stem, script_path.suffix),
        "test_{}{}".format(script_stem, script_path.suffix),
    ]

    for name in possible_names:
        test_path = tests_dir / name
        if test_path.exists():
            return test_path

    return None

def run_tests(script_type=None, script_name=None):
    """
    运行测试

    Args:
        script_type: 可选，指定脚本类型
        script_name: 可选，指定脚本名称
    """
    config = load_config()
    scripts = discover_scripts(script_type)

    # 如果指定了脚本名称，只运行该脚本
    if script_name:
        for stype, script_list in scripts.items():
            for script in script_list:
                if script.name == script_name or script.stem == script_name:
                    scripts = {stype: [script]}
                    break

    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    results = []

    print("=" * 60)
    print(u"🧪 ScriptCollection 测试运行器")
    print("=" * 60)

    for stype, script_list in scripts.items():
        if not script_list:
            continue

        print(u"\n📁 {} 脚本测试".format(stype.upper()))
        print("-" * 40)

        for script in script_list:
            total_tests += 1

            # 查找测试文件
            test_file = find_test_file(script, stype)

            # 根据类型运行测试
            if stype in ['python2', 'python3']:
                success, output, elapsed = run_python_test(script, test_file, stype)
            elif stype == 'shell':
                success, output, elapsed = run_shell_test(script, test_file)
            elif stype == 'batch':
                success, output, elapsed = run_batch_test(script, test_file)
            else:
                print(u"  ⚠️  跳过未知类型: {}".format(script.name))
                continue

            # 记录结果
            try:
                relative_path = str(script.relative_to(PROJECT_ROOT))
            except:
                relative_path = str(script)

            result = {
                'script': relative_path,
                'type': stype,
                'success': success,
                'elapsed': elapsed,
                'output': output
            }
            results.append(result)

            # 显示结果
            status = u"✅" if success else u"❌"
            print(u"  {} {} ({:.2f}s)".format(status, script.name, elapsed))

            if success:
                passed_tests += 1
            else:
                failed_tests += 1
                if output:
                    # 只显示错误输出的前几行
                    error_lines = output.strip().split('\n')[:3]
                    for line in error_lines:
                        print(u"      {}".format(line))

    # 显示总结
    print("\n" + "=" * 60)
    print(u"📊 测试总结")
    print("=" * 60)
    print(u"  总计: {}".format(total_tests))
    print(u"  通过: {} ✅".format(passed_tests))
    print(u"  失败: {} ❌".format(failed_tests))

    if failed_tests > 0:
        print(u"\n💡 提示: 查看详细错误信息，请运行带 --verbose 参数的命令")
        return 1

    return 0

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='ScriptCollection 统一测试运行器')
    parser.add_argument('--type', '-t', help='指定脚本类型 (batch/shell/python2/python3)')
    parser.add_argument('--script', '-s', help='指定脚本名称')
    parser.add_argument('--verbose', '-v', action='store_true', help='显示详细输出')
    parser.add_argument('--list', '-l', action='store_true', help='列出所有脚本')

    args = parser.parse_args()

    if args.list:
        scripts = discover_scripts(args.type)
        print(u"📜 发现的脚本:")
        for stype, script_list in scripts.items():
            if script_list:
                print(u"\n  {}:".format(stype.upper()))
                for script in script_list:
                    print(u"    - {}".format(script.name))
        return 0

    return run_tests(args.type, args.script)

if __name__ == '__main__':
    sys.exit(main())
