#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ScriptCollection 环境初始化工具
描述: 初始化统一运行环境，包括创建虚拟环境、安装依赖等
作者: ScriptCollection Team
创建日期: 2026-06-17

使用方法:
    python tools/init_env.py
    python tools/init_env.py --check
    python tools/init_env.py --create-venv
    python tools/init_env.py --install-deps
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
import platform
import shutil

# 添加项目根目录到路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

# Python 2/3 兼容性
PY2 = sys.version_info[0] == 2

# 保存原始的 stdout/stdin 引用（避免被覆盖）
_original_stdout = sys.stdout
_original_stdin = sys.stdin

def safe_print(text):
    """安全打印，处理编码问题，兼容 PowerShell 和 CMD"""
    try:
        if PY2 and isinstance(text, unicode):
            text = text.encode('utf-8', errors='replace')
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
                prompt = prompt.encode('utf-8', errors='replace')
            return _original_stdin.readline().strip()
        else:
            # Python 3
            return _original_stdin.readline().strip()
    except (IOError, OSError, EOFError):
        return ''

if not PY2:
    # Python 3: unicode 就是 str
    unicode = str


class Colors:
    """终端颜色"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    RESET = '\033[0m'


def print_header(text):
    """打印标题"""
    safe_print("\n{0}{1}".format(Colors.BLUE, '='*60))
    safe_print("  {0}".format(text))
    safe_print("{0}{1}\n".format('='*60, Colors.RESET))


def print_success(text):
    """打印成功信息"""
    safe_print("{0}OK {1}{2}".format(Colors.GREEN, text, Colors.RESET))


def print_warning(text):
    """打印警告信息"""
    safe_print("{0}WARN {1}{2}".format(Colors.YELLOW, text, Colors.RESET))


def print_error(text):
    """打印错误信息"""
    safe_print("{0}FAIL {1}{2}".format(Colors.RED, text, Colors.RESET))


def check_python_version():
    """检查 Python 版本"""
    safe_print("检查 Python 版本...")

    version = sys.version_info
    if version < (3, 6):
        print_warning("当前 Python 版本 {0}.{1}，部分功能可能受限".format(version[0], version[1]))
        safe_print("  推荐使用 Python 3.6+ 以获得最佳体验")
        safe_print("  当前将继续使用 Python {0}.{1}".format(version[0], version[1]))
        return True

    print_success("Python 版本 {0}.{1}.{2}".format(version[0], version[1], version[2]))
    return True


def check_pip():
    """检查 pip 是否可用"""
    safe_print("\n检查 pip...")

    try:
        proc = subprocess.Popen(
            [sys.executable, '-m', 'pip', '--version'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        stdout, _ = proc.communicate()

        if proc.returncode == 0:
            if not PY2:
                version_info = stdout.decode('utf-8', errors='replace').strip()
            else:
                version_info = stdout.strip()
            print_success("pip 可用: {0}".format(version_info.split('\n')[0]))
            return True
    except (OSError, IOError):
        pass

    print_error("pip 不可用")
    safe_print("请安装 pip: https://pip.pypa.io/en/stable/installing/")
    return False


def check_venv():
    """检查 venv 模块是否可用"""
    safe_print("\n检查 venv 模块...")

    if sys.version_info < (3, 6):
        print_warning("Python 2.7 不支持 venv，将使用 virtualenv")
        return check_virtualenv()

    try:
        proc = subprocess.Popen(
            [sys.executable, '-m', 'venv', '--help'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        proc.communicate()

        if proc.returncode == 0:
            print_success("venv 模块可用")
            return True
    except (OSError, IOError):
        pass

    print_error("venv 模块不可用")
    safe_print("请安装 venv: sudo apt-get install python3-venv (Ubuntu/Debian)")
    return False


def check_virtualenv():
    """检查 virtualenv 是否可用（Python 2.7 备用方案）"""
    try:
        proc = subprocess.Popen(
            ['virtualenv', '--version'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        proc.communicate()

        if proc.returncode == 0:
            print_success("virtualenv 可用（Python 2.7 备用方案）")
            return True
    except (OSError, IOError):
        pass

    print_warning("virtualenv 未安装")
    safe_print("  安装命令: pip install virtualenv")
    return False


def create_venv(force=False):
    """
    创建 Python 虚拟环境

    Args:
        force: 如果为 True，强制删除已存在的虚拟环境并重新创建
    """
    venv_dir = os.path.join(PROJECT_ROOT, '.venv')

    safe_print("\n创建虚拟环境...")

    # 检查是否已存在
    if os.path.exists(venv_dir):
        print_warning("虚拟环境已存在: {0}".format(venv_dir))
        if force:
            safe_print("强制删除旧的虚拟环境...")
            shutil.rmtree(venv_dir)
        else:
            # 非交互模式，跳过创建
            safe_print("跳过创建（使用 --force 强制重建）")
            return True

    # 根据 Python 版本选择创建方式
    if sys.version_info >= (3, 6):
        return create_venv_modern(venv_dir)
    else:
        return create_venv_virtualenv(venv_dir)


def create_venv_modern(venv_dir):
    """使用 venv 模块创建虚拟环境（Python 3.6+）"""
    try:
        safe_print("正在创建虚拟环境: {0}".format(venv_dir))
        proc = subprocess.Popen(
            [sys.executable, '-m', 'venv', venv_dir],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=PROJECT_ROOT
        )
        stdout, stderr = proc.communicate()

        if proc.returncode == 0:
            print_success("虚拟环境创建成功")
            return True
        else:
            if not PY2:
                error_msg = stderr.decode('utf-8', errors='replace')
            else:
                error_msg = stderr
            print_error("虚拟环境创建失败: {0}".format(error_msg))
            return False

    except Exception as e:
        print_error("虚拟环境创建失败: {0}".format(str(e)))
        return False


def create_venv_virtualenv(venv_dir):
    """使用 virtualenv 创建虚拟环境（Python 2.7）"""
    try:
        safe_print("正在使用 virtualenv 创建: {0}".format(venv_dir))
        proc = subprocess.Popen(
            ['virtualenv', venv_dir],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=PROJECT_ROOT
        )
        stdout, stderr = proc.communicate()

        if proc.returncode == 0:
            print_success("虚拟环境创建成功（使用 virtualenv）")
            return True
        else:
            if not PY2:
                error_msg = stderr.decode('utf-8', errors='replace')
            else:
                error_msg = stderr
            print_error("虚拟环境创建失败: {0}".format(error_msg))
            safe_print("请安装 virtualenv: pip install virtualenv")
            return False

    except Exception as e:
        print_error("虚拟环境创建失败: {0}".format(str(e)))
        safe_print("请安装 virtualenv: pip install virtualenv")
        return False


def get_venv_python():
    """获取虚拟环境的 Python 解释器路径"""
    venv_dir = os.path.join(PROJECT_ROOT, '.venv')

    if not os.path.exists(venv_dir):
        return None

    if sys.platform == 'win32':
        python_path = os.path.join(venv_dir, 'Scripts', 'python.exe')
    else:
        python_path = os.path.join(venv_dir, 'bin', 'python')

    if os.path.exists(python_path):
        return python_path

    return None


def get_venv_pip():
    """获取虚拟环境的 pip 路径"""
    venv_dir = os.path.join(PROJECT_ROOT, '.venv')

    if not os.path.exists(venv_dir):
        return None

    if sys.platform == 'win32':
        pip_path = os.path.join(venv_dir, 'Scripts', 'pip.exe')
    else:
        pip_path = os.path.join(venv_dir, 'bin', 'pip')

    if os.path.exists(pip_path):
        return pip_path

    return None


def install_dependencies():
    """安装项目依赖"""
    safe_print("\n安装项目依赖...")

    requirements_file = os.path.join(PROJECT_ROOT, 'requirements.txt')

    # 检查 requirements.txt 是否存在
    if not os.path.exists(requirements_file):
        print_warning("requirements.txt 不存在，创建默认文件")
        create_requirements_file()

    # 获取 pip 路径
    pip_path = get_venv_pip()
    if pip_path is None:
        pip_path = sys.executable
        use_module = True
    else:
        use_module = False

    # 升级 pip
    safe_print("升级 pip...")
    try:
        if use_module:
            cmd = [pip_path, '-m', 'pip', 'install', '--upgrade', 'pip']
        else:
            cmd = [pip_path, 'install', '--upgrade', 'pip']

        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=PROJECT_ROOT
        )
        proc.communicate()
    except Exception as e:
        print_warning("pip 升级失败: {0}".format(str(e)))

    # 安装依赖
    safe_print("安装依赖...")
    try:
        if use_module:
            cmd = [
                pip_path, '-m', 'pip', 'install',
                '-r', requirements_file,
                '-i', 'https://pypi.tuna.tsinghua.edu.cn/simple/',
                '--trusted-host', 'pypi.tuna.tsinghua.edu.cn'
            ]
        else:
            cmd = [
                pip_path, 'install',
                '-r', requirements_file,
                '-i', 'https://pypi.tuna.tsinghua.edu.cn/simple/',
                '--trusted-host', 'pypi.tuna.tsinghua.edu.cn'
            ]

        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=PROJECT_ROOT
        )
        stdout, stderr = proc.communicate()

        if proc.returncode == 0:
            print_success("依赖安装成功")
            if not PY2:
                output = stdout.decode('utf-8', errors='replace')
            else:
                output = stdout
            if output:
                lines = output.strip().split('\n')
                for line in lines[-5:]:
                    safe_print("  {0}".format(line))
            return True
        else:
            if not PY2:
                error_msg = stderr.decode('utf-8', errors='replace')
            else:
                error_msg = stderr
            print_error("依赖安装失败: {0}".format(error_msg))
            return False

    except Exception as e:
        print_error("依赖安装失败: {0}".format(str(e)))
        return False


def create_requirements_file():
    """创建默认的 requirements.txt"""
    requirements_file = os.path.join(PROJECT_ROOT, 'requirements.txt')

    requirements = """# ScriptCollection 依赖
# 本项目主要使用 Python 标准库，无需额外依赖
# 如需添加第三方库，请在此文件添加

# 示例:
# requests>=2.25.0
# pyyaml>=5.4
"""

    with open(requirements_file, 'w') as f:
        f.write(requirements)

    print_success("requirements.txt 创建成功")


def check_git():
    """检查 Git 是否安装"""
    safe_print("\n检查 Git...")

    def which(cmd):
        for path in os.environ.get('PATH', '').split(os.pathsep):
            cmd_path = os.path.join(path, cmd)
            if sys.platform == 'win32':
                for ext in ['.exe', '.bat', '.cmd']:
                    if os.path.isfile(cmd_path + ext):
                        return True
            if os.path.isfile(cmd_path) and os.access(cmd_path, os.X_OK):
                return True
        return False

    if which('git'):
        print_success("Git 已安装")

        try:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            proc = subprocess.Popen(
                ['git', 'config', '--global', 'user.name'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=project_root
            )
            stdout, _ = proc.communicate()
            if not PY2:
                git_user = stdout.decode('utf-8', errors='replace').strip()
            else:
                git_user = stdout.strip()

            if git_user:
                safe_print("  Git 用户: {0}".format(git_user))
            else:
                print_warning("Git 用户未配置")
                safe_print("  建议执行: git config --global user.name \"Your Name\"")
                safe_print("  建议执行: git config --global user.email \"your@email.com\"")

        except (OSError, IOError):
            pass

        return True
    else:
        print_warning("Git 未安装")
        safe_print("建议从 https://git-scm.com 下载并安装 Git")
        return False


def setup_git_bash():
    """设置 Git Bash（Windows）"""
    if sys.platform != 'win32':
        return True

    safe_print("\n检查 Git Bash...")

    possible_paths = [
        'C:\\Program Files\\Git\\bin\\bash.exe',
        'C:\\Program Files (x86)\\Git\\bin\\bash.exe',
        os.path.expandvars('%LOCALAPPDATA%\\Programs\\Git\\bin\\bash.exe'),
    ]

    for path in possible_paths:
        if os.path.exists(path):
            print_success("Git Bash 已找到: {0}".format(path))
            return True

    print_warning("Git Bash 未找到")
    safe_print("建议安装 Git for Windows: https://git-scm.com/download/win")
    return False


def create_activation_scripts():
    """创建环境激活脚本"""
    safe_print("\n创建环境激活脚本...")

    venv_dir = os.path.join(PROJECT_ROOT, '.venv')

    if not os.path.exists(venv_dir):
        print_warning("虚拟环境未创建，跳过创建激活脚本")
        return False

    if sys.platform == 'win32':
        # PowerShell 激活脚本
        ps_script = os.path.join(PROJECT_ROOT, 'tools', 'Activate.ps1')
        with open(ps_script, 'w') as f:
            f.write("""# ScriptCollection 环境激活脚本 (PowerShell)
# 使用方法: .\\tools\\Activate.ps1

$venvPath = Join-Path $PSScriptRoot '..' '.venv'
$activateScript = Join-Path $venvPath 'Scripts' 'Activate.ps1'

if (Test-Path $activateScript) {
    & $activateScript
    Write-Host "虚拟环境已激活" -ForegroundColor Green
    Write-Host "Python: $(python --version)" -ForegroundColor Cyan
} else {
    Write-Host "虚拟环境激活脚本不存在: $activateScript" -ForegroundColor Red
    Write-Host "请先运行: python tools/init_env.py --create-venv" -ForegroundColor Yellow
}
""")

        # CMD 激活脚本 - 使用原始字符串
        cmd_script = os.path.join(PROJECT_ROOT, 'tools', 'activate.bat')
        with open(cmd_script, 'w') as f:
            f.write(r"""@echo off
REM ScriptCollection 环境激活脚本 (CMD)
REM 使用方法: tools\activate.bat

set "VENV_PATH=%~dp0..\.venv"
set "ACTIVATE_BAT=%VENV_PATH%\Scripts\activate.bat"

if exist "%ACTIVATE_BAT%" (
    call "%ACTIVATE_BAT%"
    echo 虚拟环境已激活
    python --version
) else (
    echo 虚拟环境激活脚本不存在: %ACTIVATE_BAT%
    echo 请先运行: python tools/init_env.py --create-venv
)
""")

        print_success("Windows 激活脚本创建成功")

    else:
        bash_script = os.path.join(PROJECT_ROOT, 'tools', 'activate.sh')
        with open(bash_script, 'w') as f:
            f.write("""#!/bin/bash
# ScriptCollection 环境激活脚本 (Bash)
# 使用方法: source tools/activate.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PATH="$SCRIPT_DIR/../.venv"
ACTIVATE_SCRIPT="$VENV_PATH/bin/activate"

if [ -f "$ACTIVATE_SCRIPT" ]; then
    source "$ACTIVATE_SCRIPT"
    echo "虚拟环境已激活"
    python --version
else
    echo "虚拟环境激活脚本不存在: $ACTIVATE_SCRIPT"
    echo "请先运行: python tools/init_env.py --create-venv"
fi
""")
        if not PY2:
            os.chmod(bash_script, 0o755)
        print_success("Unix 激活脚本创建成功")

    return True


def print_summary(results):
    """打印总结"""
    print_header("环境初始化总结")

    total = len(results)
    if isinstance(results, dict):
        passed = sum(1 for v in results.values() if v)
    else:
        passed = sum(1 for _, success in results if success)
    failed = total - passed

    safe_print("总计: {0} 项检查".format(total))
    safe_print("通过: {0} 项".format(passed))
    safe_print("失败: {0} 项".format(failed))

    if failed == 0:
        print_success("\n环境初始化完成！")
    else:
        print_warning("\n有 {0} 项需要注意".format(failed))

    safe_print("\n后续步骤:")
    if isinstance(results, dict) and not results.get('venv_created', False):
        safe_print("  1. 创建虚拟环境: python tools/init_env.py --create-venv")
        safe_print("  2. 安装依赖: python tools/init_env.py --install-deps")
    safe_print("  3. 激活虚拟环境:")
    if sys.platform == 'win32':
        safe_print("     PowerShell: . .\\tools\\Activate.ps1")
        safe_print("     CMD: tools\\activate.bat")
    else:
        safe_print("     Bash: source tools/activate.sh")
    safe_print("  4. 运行脚本: python tools/run_script.py scripts/python3/hello.py")


def main():
    """主函数"""
    print_header("ScriptCollection 环境初始化工具")

    results = {}

    if '--check' in sys.argv:
        safe_print("检查环境状态...\n")
        results['python'] = check_python_version()
        results['pip'] = check_pip()
        results['venv_module'] = check_venv()
        results['git'] = check_git()
        if sys.platform == 'win32':
            results['git_bash'] = setup_git_bash()

    elif '--create-venv' in sys.argv:
        if check_python_version() and check_venv():
            # 检查是否有 --force 参数
            force = '--force' in sys.argv
            results['venv_created'] = create_venv(force=force)
            if results['venv_created']:
                results['activation_scripts'] = create_activation_scripts()

    elif '--install-deps' in sys.argv:
        if check_pip():
            results['deps_installed'] = install_dependencies()

    else:
        safe_print("开始完整环境初始化...\n")

        results['python'] = check_python_version()
        results['pip'] = check_pip()
        results['venv_module'] = check_venv()
        results['git'] = check_git()

        if sys.platform == 'win32':
            results['git_bash'] = setup_git_bash()

        if results['venv_module']:
            # 检查是否有 --force 参数
            force = '--force' in sys.argv
            results['venv_created'] = create_venv(force=force)

            if results['venv_created']:
                results['activation_scripts'] = create_activation_scripts()
                results['deps_installed'] = install_dependencies()

    print_summary(results)

    return 0


if __name__ == '__main__':
    sys.exit(main())
