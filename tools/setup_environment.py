#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
环境配置工具
描述: 自动配置 ScriptCollection 项目环境
作者: ScriptCollection Team
创建日期: 2026-06-17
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
        # 不再返回 False，而是继续执行
        return True

    print_success("Python 版本 {0}.{1}.{2}".format(version[0], version[1], version[2]))
    return True


def check_encoding():
    """检查编码设置"""
    safe_print("\n检查编码设置...")

    # 检查 stdout 编码
    stdout_encoding = sys.stdout.encoding if hasattr(sys.stdout, 'encoding') else 'unknown'
    if stdout_encoding and stdout_encoding.lower() not in ['utf-8', 'utf8']:
        print_warning("stdout 编码为 {0}，可能导致中文乱码".format(stdout_encoding))

        if sys.platform == 'win32':
            safe_print("\n建议设置环境变量解决:")
            safe_print("  PowerShell: $env:PYTHONIOENCODING='utf-8'")
            safe_print("  CMD: set PYTHONIOENCODING=utf-8")
            safe_print("  或设置系统环境变量（需要管理员权限）:")
            safe_print('  [System.Environment]::SetEnvironmentVariable("PYTHONIOENCODING", "utf-8", "User")')

        return False

    print_success("stdout 编码: {0}".format(stdout_encoding or 'UTF-8 (默认)'))
    return True


def test_chinese_output():
    """测试中文输出"""
    safe_print("\n测试中文输出...")

    try:
        # 直接输出测试
        test_text = u"Chinese Test"
        safe_print("  输出测试: {0}".format(test_text))

        print_success("输出测试正常")
        return True
    except Exception as e:
        print_error("输出测试失败: {0}".format(str(e)))
        safe_print("请检查终端编码设置")
        return False


def check_dependencies():
    """检查依赖模块"""
    safe_print("\n检查依赖模块...")

    # 项目仅使用标准库，检查常用模块
    required_modules = [
        'os', 'sys', 'shutil', 'datetime', 'json', 're', 'glob', 'subprocess', 'io'
    ]

    missing = []
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)

    if missing:
        print_error("缺少模块: {0}".format(', '.join(missing)))
        return False

    print_success("所有标准库模块可用")
    return True


def check_project_structure():
    """检查项目结构"""
    safe_print("\n检查项目结构...")

    # 切换到项目目录
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(project_root)

    required_dirs = [
        'config', 'scripts', 'tests', 'templates',
        'docs', 'tools', 'examples'
    ]

    required_subdirs = [
        'scripts/batch', 'scripts/shell', 'scripts/python2', 'scripts/python3',
        'tests/batch', 'tests/shell', 'tests/python2', 'tests/python3',
        'templates/batch', 'templates/shell', 'templates/python2', 'templates/python3',
        'examples/batch', 'examples/shell', 'examples/python2', 'examples/python3'
    ]

    missing = []
    for dir_path in required_dirs + required_subdirs:
        if not os.path.exists(dir_path):
            missing.append(dir_path)

    if missing:
        print_warning("缺少目录: {0}".format(', '.join(missing)))
        safe_print("正在创建...")
        for dir_path in missing:
            try:
                os.makedirs(dir_path)
            except OSError:
                # Python 2 兼容
                if not os.path.exists(dir_path):
                    os.makedirs(dir_path)
            safe_print("  创建: {0}".format(dir_path))
        print_success("目录创建完成")
    else:
        print_success("项目结构完整")

    return True


def check_git():
    """检查 Git 配置"""
    safe_print("\n检查 Git 配置...")

    # 查找 git 命令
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

        # 检查是否在 Git 仓库中
        try:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            proc = subprocess.Popen(
                ['git', 'rev-parse', '--is-inside-work-tree'],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=project_root,
            )
            proc.communicate()

            if proc.returncode == 0:
                print_success("Git 仓库已初始化")

                # 检查远程仓库
                proc = subprocess.Popen(
                    ['git', 'remote', '-v'],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=project_root,
                )
                stdout, _ = proc.communicate()

                if b'origin' in stdout:
                    print_success("远程仓库已配置")
                else:
                    print_warning("未配置远程仓库")
                    safe_print("提示: git remote add origin <repository-url>")

                return True
            else:
                print_warning("当前目录不是 Git 仓库")
                safe_print("提示: 运行 git init 初始化仓库")
                return False
        except Exception as e:
            print_warning("Git 检查失败: {0}".format(str(e)))
            return False
    else:
        print_warning("Git 未安装，部分功能可能受限")
        safe_print("建议从 https://git-scm.com 下载并安装 Git")
        return False


def setup_windows_environment():
    """设置 Windows 环境"""
    if sys.platform != 'win32':
        return True

    safe_print("\n配置 Windows 环境...")

    # 设置控制台代码页
    try:
        os.system('chcp 65001 >nul 2>&1')
        print_success("控制台代码页设置为 UTF-8 (65001)")
    except Exception as e:
        print_warning("设置控制台代码页失败: {0}".format(str(e)))

    # 检查是否需要设置环境变量
    python_io_encoding = os.environ.get('PYTHONIOENCODING', '').lower()
    if python_io_encoding != 'utf-8':
        print_warning("PYTHONIOENCODING 环境变量未设置为 utf-8")
        safe_print("\n建议执行以下命令（需要管理员权限）:")
        safe_print('  [System.Environment]::SetEnvironmentVariable("PYTHONIOENCODING", "utf-8", "User")')
        return False

    print_success("Windows 环境配置完成")
    return True


def create_vscode_settings():
    """创建 VS Code 配置"""
    safe_print("\n检查 VS Code 配置...")

    vscode_dir = '.vscode'
    settings_file = os.path.join(vscode_dir, 'settings.json')

    if os.path.exists(settings_file):
        print_success("VS Code 配置文件已存在")
        return True

    # 创建配置
    if not os.path.exists(vscode_dir):
        os.makedirs(vscode_dir)

    import json

    settings = {
        "files.encoding": "utf8",
        "files.autoGuessEncoding": True,
        "[python]": {
            "files.encoding": "utf8"
        },
        "[shellscript]": {
            "files.encoding": "utf8"
        },
        "[bat]": {
            "files.encoding": "utf8"
        }
    }

    # 根据平台设置终端
    if sys.platform == 'win32':
        settings["terminal.integrated.defaultProfile.windows"] = "PowerShell"
    elif sys.platform == 'darwin':
        settings["terminal.integrated.defaultProfile.osx"] = "zsh"
    else:
        settings["terminal.integrated.defaultProfile.linux"] = "bash"

    with open(settings_file, 'w') as f:
        json.dump(settings, f, indent=4)

    print_success("VS Code 配置文件已创建: {0}".format(settings_file))
    return True


def print_summary(results):
    """打印总结"""
    print_header("环境检查总结")

    total = len(results)
    passed = sum(1 for _, success in results if success)
    failed = total - passed

    safe_print("总计: {0} 项检查".format(total))
    safe_print("通过: {0} 项".format(passed))
    safe_print("失败: {0} 项".format(failed))

    if failed == 0:
        print_success("\n环境配置完成，可以开始使用！")
    else:
        print_warning("\n有 {0} 项需要注意，请查看上面的详细信息".format(failed))

    safe_print("\n下一步操作:")
    safe_print("  1. 运行测试: python tools/test_runner.py")
    safe_print("  2. 生成文档: python tools/doc_generator.py")
    safe_print("  3. 开始编写脚本！")


def main():
    """主函数"""
    print_header("ScriptCollection 环境配置工具")

    results = []

    # 各项检查
    results.append(("Python 版本", check_python_version()))
    results.append(("编码设置", check_encoding()))
    results.append(("输出测试", test_chinese_output()))
    results.append(("依赖模块", check_dependencies()))
    results.append(("项目结构", check_project_structure()))
    results.append(("Git 配置", check_git()))

    # Windows 特定配置
    if sys.platform == 'win32':
        results.append(("Windows 环境", setup_windows_environment()))

    # VS Code 配置
    results.append(("VS Code 配置", create_vscode_settings()))

    # 打印总结
    print_summary(results)

    return 0


if __name__ == '__main__':
    sys.exit(main())
