#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ScriptCollection 统一脚本运行器
描述: 提供统一的脚本运行环境，避免环境差异导致的执行结果不同
作者: ScriptCollection Team
创建日期: 2026-06-17

使用方法:
    python tools/run_script.py <script_path> [args...]
    python tools/run_script.py --list
    python tools/run_script.py --info
    python tools/run_script.py --help
"""

from __future__ import print_function
import sys
import os

# Set UTF-8 encoding to fix PowerShell garbled text
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')

import subprocess
import time
import platform

# 添加项目根目录到路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# Python 2/3 兼容性
PY2 = sys.version_info[0] == 2

# 检测是否在 PowerShell 中运行
def _is_powershell():
    """检测是否在 PowerShell 环境中运行"""
    if sys.platform != 'win32':
        return False
    # 检查 PowerShell 环境变量
    return 'PSMODULEPATH' in os.environ or 'POWERSHELL_DISTRIBUTION_CHANNEL' in os.environ

# 获取正确的输出编码
def _get_output_encoding():
    """获取正确的输出编码，兼容 PowerShell 和 CMD"""
    if sys.platform == 'win32':
        if _is_powershell():
            # PowerShell 使用系统编码
            return sys.getdefaultencoding()
        else:
            # CMD 使用 UTF-8
            return 'utf-8'
    return 'utf-8'

_output_encoding = _get_output_encoding()

# 保存原始的 stdout/stdin 引用（避免被覆盖）
_original_stdout = sys.stdout
_original_stdin = sys.stdin

def safe_print(text):
    """安全打印，处理编码问题，兼容 PowerShell 和 CMD"""
    try:
        if PY2 and isinstance(text, unicode):
            text = text.encode(_output_encoding, errors='replace')
        elif isinstance(text, str) and _output_encoding != 'utf-8':
            # Python 3: 需要编码转换
            try:
                text = text.encode(_output_encoding, errors='replace').decode(_output_encoding)
            except (UnicodeDecodeError, UnicodeEncodeError):
                pass
        _original_stdout.write(text + '\n')
        _original_stdout.flush()
    except (IOError, OSError):
        # stdout 被关闭时忽略
        pass

def safe_input(prompt=""):
    """安全输入，兼容 PowerShell 和 CMD"""
    try:
        if PY2:
            # Python 2
            if isinstance(prompt, unicode):
                prompt = prompt.encode(_output_encoding, errors='replace')
            return _original_stdin.readline().strip()
        else:
            # Python 3
            return _original_stdin.readline().strip()
    except (IOError, OSError, EOFError):
        return ''

if not PY2:
    # Python 3: unicode 就是 str
    unicode = str


class ScriptRunner:
    """统一脚本运行器"""

    def __init__(self):
        """初始化运行器"""
        self.config = self._load_config()
        self.python_executable = self._find_python()
        self.shell_executable = self._find_shell()
        self.git_bash_executable = self._find_git_bash()

    def _load_config(self):
        """加载环境配置"""
        # 默认配置
        config = {
            'python': {
                'version': '3.9',
                'venv_dir': '.venv',
                'requirements': 'requirements.txt'
            },
            'shell': {
                'type': 'bash',
                'windows': {
                    'preferred': 'git_bash',
                    'paths': [
                        'C:\\Program Files\\Git\\bin\\bash.exe',
                        'C:\\Program Files (x86)\\Git\\bin\\bash.exe'
                    ]
                }
            },
            'environment_variables': {
                'PYTHONIOENCODING': 'utf-8',
                'LANG': 'en_US.UTF-8',
                'LC_ALL': 'en_US.UTF-8'
            },
            'execution': {
                'default_timeout': 60,
                'max_timeout': 300,
                'encoding': 'utf-8'
            }
        }

        return config

    def _find_python(self):
        """查找 Python 解释器"""
        # 1. 检查虚拟环境
        venv_dir = os.path.join(PROJECT_ROOT, self.config['python']['venv_dir'])
        if os.path.exists(venv_dir):
            if sys.platform == 'win32':
                python_path = os.path.join(venv_dir, 'Scripts', 'python.exe')
            else:
                python_path = os.path.join(venv_dir, 'bin', 'python')

            if os.path.exists(python_path):
                return python_path

        # 2. 使用当前 Python (使用 sys.executable 确保路径正确)
        # Windows 上 Python 3 可能是 python3.exe 而不是 python.exe
        return sys.executable

    def _find_shell(self):
        """查找 Shell 解释器"""
        if sys.platform == 'win32':
            return self._find_git_bash()
        else:
            # Linux/macOS
            for path in ['/bin/bash', '/usr/bin/bash', '/usr/local/bin/bash']:
                if os.path.exists(path):
                    return path
        return None

    def _find_git_bash(self):
        """查找 Git Bash（Windows）"""
        if sys.platform != 'win32':
            return None

        # 常见的 Git 安装路径
        possible_paths = [
            'C:\\Program Files\\Git\\bin\\bash.exe',
            'C:\\Program Files (x86)\\Git\\bin\\bash.exe',
            os.path.expandvars('%LOCALAPPDATA%\\Programs\\Git\\bin\\bash.exe'),
            os.path.expandvars('%PROGRAMFILES%\\Git\\bin\\bash.exe'),
            os.path.expandvars('%PROGRAMFILES(X86)%\\Git\\bin\\bash.exe'),
        ]

        for path in possible_paths:
            if os.path.exists(path):
                return path

        return None

    def run_python_script(self, script_path, args=None, use_venv=True):
        """运行 Python 脚本"""
        if args is None:
            args = []

        # 确定 Python 解释器
        python = self.python_executable

        # 根据脚本路径判断 Python 版本
        # 如果脚本在 python2 目录下，使用 python2
        script_dir = os.path.dirname(script_path)
        if 'python2' in script_dir.replace('\\', '/'):
            # 尝试使用 python2 或 python
            try:
                subprocess.Popen(['python', '--version'], stdout=subprocess.PIPE, stderr=subprocess.PIPE).communicate()
                python = 'python'
            except (OSError, IOError):
                # 如果 python 不可用，继续使用 python3
                pass

        if python is None:
            return {'success': False, 'error': 'Python 解释器未找到'}

        # 构建命令
        cmd = [python, script_path] + args

        # 设置环境变量
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        env['PROJECT_ROOT'] = PROJECT_ROOT

        # 如果在虚拟环境中，添加虚拟环境的库路径
        if use_venv:
            venv_dir = os.path.join(PROJECT_ROOT, self.config['python']['venv_dir'])
            if os.path.exists(venv_dir):
                if sys.platform == 'win32':
                    venv_lib = os.path.join(venv_dir, 'Lib', 'site-packages')
                    python_version = 'python{0}'.format(sys.version[:3])
                    venv_lib_alt = os.path.join(venv_dir, 'Lib', python_version, 'site-packages')
                else:
                    venv_lib = os.path.join(venv_dir, 'lib', 'python' + sys.version[:3], 'site-packages')
                    venv_lib_alt = venv_lib

                for lib_path in [venv_lib, venv_lib_alt]:
                    if os.path.exists(lib_path):
                        env['PYTHONPATH'] = lib_path + os.pathsep + env.get('PYTHONPATH', '')
                        break

        return self._execute(cmd, env)

    def run_shell_script(self, script_path, args=None):
        """运行 Shell 脚本"""
        if args is None:
            args = []

        # 确定 Shell 解释器
        shell = self.shell_executable
        if shell is None:
            return {'success': False, 'error': 'Shell 解释器未找到'}

        # 构建命令
        cmd = [shell, script_path] + args

        # 设置环境变量
        env = os.environ.copy()
        env['PROJECT_ROOT'] = PROJECT_ROOT
        env['PYTHONIOENCODING'] = 'utf-8'

        return self._execute(cmd, env)

    def run_batch_script(self, script_path, args=None):
        """运行 Batch 脚本（Windows）"""
        if sys.platform != 'win32':
            return {'success': False, 'error': 'Batch 脚本仅支持 Windows 系统'}

        if args is None:
            args = []

        # 构建命令
        cmd = ['cmd', '/c', script_path] + args

        # 设置环境变量
        env = os.environ.copy()
        env['PROJECT_ROOT'] = PROJECT_ROOT
        env['PYTHONIOENCODING'] = 'utf-8'

        return self._execute(cmd, env, use_chcp=True)

    def run_script(self, script_path, args=None):
        """自动检测并运行脚本"""
        # 检查脚本是否存在
        if not os.path.isabs(script_path):
            script_path = os.path.join(PROJECT_ROOT, script_path)

        if not os.path.exists(script_path):
            return {'success': False, 'error': '脚本文件不存在: {0}'.format(script_path)}

        # 根据扩展名选择运行方式
        ext = os.path.splitext(script_path)[1].lower()

        if ext in ['.py']:
            return self.run_python_script(script_path, args)
        elif ext in ['.sh', '.bash']:
            return self.run_shell_script(script_path, args)
        elif ext in ['.bat', '.cmd']:
            return self.run_batch_script(script_path, args)
        else:
            return {'success': False, 'error': '不支持的脚本类型: {0}'.format(ext)}

    def _execute(self, cmd, env, use_chcp=False):
        """执行命令"""
        start_time = time.time()

        try:
            # Windows 下设置 UTF-8 代码页
            if sys.platform == 'win32' and use_chcp:
                os.system('chcp 65001 >nul 2>&1')

            # 构建 Popen 参数
            popen_kwargs = {
                'stdout': subprocess.PIPE,
                'stderr': subprocess.PIPE,
                'env': env,
                'cwd': PROJECT_ROOT
            }

            # Windows 上 Python 3 可能没有 python.exe，只有 python3.exe
            # 使用 executable 参数确保使用正确的解释器
            if sys.platform == 'win32':
                # 检查是否是 Python 命令
                if 'python' in cmd[0].lower():
                    # 根据脚本路径判断 Python 版本
                    script_path = cmd[1] if len(cmd) > 1 else ''
                    if 'python2' in script_path.replace('\\', '/'):
                        # Python 2 脚本，使用 python 命令（不替换 executable）
                        pass
                    else:
                        # Python 3 脚本，使用当前 Python
                        popen_kwargs['executable'] = sys.executable

            # 执行命令
            proc = subprocess.Popen(cmd, **popen_kwargs)

            # 等待执行完成
            timeout = self.config['execution']['default_timeout']

            if sys.version_info[0] >= 3:
                # Python 3 使用 timeout 参数
                try:
                    stdout, stderr = proc.communicate(timeout=timeout)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    stdout, stderr = proc.communicate()
                    return {
                        'success': False,
                        'error': '执行超时（{0} 秒）'.format(timeout),
                        'returncode': -1,
                        'stdout': '',
                        'stderr': ''
                    }
            else:
                # Python 2.7 不使用 timeout，使用 poll
                start = time.time()
                while proc.poll() is None:
                    if time.time() - start > timeout:
                        proc.kill()
                        return {
                            'success': False,
                            'error': '执行超时（{0} 秒）'.format(timeout),
                            'returncode': -1,
                            'stdout': '',
                            'stderr': ''
                        }
                    time.sleep(0.1)
                stdout, stderr = proc.communicate()

            # 计算执行时间
            execution_time = time.time() - start_time

            # 解码输出
            encoding = self.config['execution']['encoding']
            try:
                if sys.version_info[0] >= 3:
                    stdout_str = stdout.decode(encoding, errors='replace') if stdout else ''
                    stderr_str = stderr.decode(encoding, errors='replace') if stderr else ''
                else:
                    stdout_str = stdout.decode(encoding, errors='replace') if stdout else ''
                    stderr_str = stderr.decode(encoding, errors='replace') if stderr else ''
            except (UnicodeDecodeError, AttributeError):
                stdout_str = str(stdout) if stdout else ''
                stderr_str = str(stderr) if stderr else ''

            return {
                'success': proc.returncode == 0,
                'returncode': proc.returncode,
                'stdout': stdout_str,
                'stderr': stderr_str,
                'execution_time': round(execution_time, 3),
                'command': ' '.join(cmd)
            }

        except Exception as e:
            execution_time = time.time() - start_time
            return {
                'success': False,
                'error': str(e),
                'execution_time': round(execution_time, 3),
                'command': ' '.join(cmd) if isinstance(cmd, list) else cmd
            }

    def list_scripts(self):
        """列出所有可用的脚本"""
        scripts = []

        # 脚本目录
        script_dirs = {
            'python3': os.path.join(PROJECT_ROOT, 'scripts', 'python3'),
            'python2': os.path.join(PROJECT_ROOT, 'scripts', 'python2'),
            'shell': os.path.join(PROJECT_ROOT, 'scripts', 'shell'),
            'batch': os.path.join(PROJECT_ROOT, 'scripts', 'batch'),
        }

        for script_type, script_dir in script_dirs.items():
            if os.path.exists(script_dir):
                for filename in os.listdir(script_dir):
                    filepath = os.path.join(script_dir, filename)
                    if os.path.isfile(filepath):
                        scripts.append({
                            'name': filename,
                            'type': script_type,
                            'path': filepath,
                            'size': os.path.getsize(filepath)
                        })

        return scripts

    def get_environment_info(self):
        """获取环境信息"""
        info = {
            'platform': platform.system(),
            'platform_version': platform.version(),
            'python_version': platform.python_version(),
            'python_executable': self.python_executable,
            'shell_executable': self.shell_executable,
            'git_bash_executable': self.git_bash_executable,
            'project_root': PROJECT_ROOT,
            'venv_exists': os.path.exists(os.path.join(PROJECT_ROOT, self.config['python']['venv_dir'])),
            'requirements_exists': os.path.exists(os.path.join(PROJECT_ROOT, self.config['python']['requirements']))
        }
        return info


def print_usage():
    """打印使用说明"""
    safe_print("""
ScriptCollection 统一脚本运行器
================================

使用方法:
    python tools/run_script.py <script_path] [args...]
    python tools/run_script.py --list
    python tools/run_script.py --info
    python tools/run_script.py --help

示例:
    # 运行 Python 脚本
    python tools/run_script.py scripts/python3/hello.py

    # 运行 Shell 脚本
    python tools/run_script.py scripts/shell/hello.sh

    # 运行 Batch 脚本
    python tools/run_script.py scripts/batch/hello.bat

    # 列出所有脚本
    python tools/run_script.py --list

    # 查看环境信息
    python tools/run_script.py --info

支持的文件类型:
    .py   - Python 脚本
    .sh   - Shell 脚本
    .bat  - Batch 脚本 (Windows)
""")


def main():
    """主函数"""
    # 解析命令行参数
    if len(sys.argv) < 2:
        print_usage()
        return 1

    # 创建运行器
    runner = ScriptRunner()

    # 特殊命令
    if sys.argv[1] == '--help' or sys.argv[1] == '-h':
        print_usage()
        return 0

    elif sys.argv[1] == '--list' or sys.argv[1] == '-l':
        scripts = runner.list_scripts()
        if not scripts:
            safe_print("未找到任何脚本")
            return 0

        safe_print("\n可用的脚本:")
        safe_print("-" * 70)
        safe_print("{0:<20} {1:<10} {2:<15} {3:<10}".format("名称", "类型", "大小", "路径"))
        safe_print("-" * 70)

        for script in scripts:
            size_str = "{0} B".format(script['size'])
            rel_path = os.path.relpath(script['path'], PROJECT_ROOT)
            safe_print("{0:<20} {1:<10} {2:<15} {3:<10}".format(
                script['name'],
                script['type'],
                size_str,
                rel_path
            ))

        safe_print("-" * 70)
        safe_print("共 {0} 个脚本".format(len(scripts)))
        return 0

    elif sys.argv[1] == '--info' or sys.argv[1] == '-i':
        info = runner.get_environment_info()
        safe_print("\n环境信息:")
        safe_print("-" * 50)
        safe_print("操作系统: {0} {1}".format(info['platform'], info['platform_version']))
        safe_print("Python 版本: {0}".format(info['python_version']))
        safe_print("Python 解释器: {0}".format(info['python_executable'] or '未找到'))
        safe_print("Shell 解释器: {0}".format(info['shell_executable'] or '未找到'))
        safe_print("Git Bash: {0}".format(info['git_bash_executable'] or '未找到'))
        safe_print("项目根目录: {0}".format(info['project_root']))
        safe_print("虚拟环境: {0}".format('已创建' if info['venv_exists'] else '未创建'))
        safe_print("requirements.txt: {0}".format('存在' if info['requirements_exists'] else '不存在'))
        safe_print("-" * 50)
        return 0

    # 运行脚本
    script_path = sys.argv[1]
    script_args = sys.argv[2:]

    safe_print("\n运行脚本: {0}".format(script_path))
    safe_print("-" * 50)

    result = runner.run_script(script_path, script_args)

    # 输出结果
    if result['success']:
        safe_print("\n[OK] 执行成功")
        safe_print("  返回码: {0}".format(result['returncode']))
        safe_print("  执行时间: {0} 秒".format(result['execution_time']))

        if result['stdout']:
            safe_print("\n--- 标准输出 ---")
            safe_print(result['stdout'])

        if result['stderr']:
            safe_print("\n--- 错误输出 ---")
            safe_print(result['stderr'])

        return 0
    else:
        safe_print("\n[FAIL] 执行失败")
        if 'error' in result:
            safe_print("  错误: {0}".format(result['error']))
        safe_print("  返回码: {0}".format(result.get('returncode', -1)))
        safe_print("  执行时间: {0} 秒".format(result['execution_time']))

        if result['stdout']:
            safe_print("\n--- 标准输出 ---")
            safe_print(result['stdout'])

        if result['stderr']:
            safe_print("\n--- 错误输出 ---")
            safe_print(result['stderr'])

        return 1


if __name__ == '__main__':
    sys.exit(main())
