#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ScriptCollection 脚本模板生成器

快速创建符合项目规范的脚本模板
"""

from __future__ import print_function
import os
import sys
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
            import codecs
            with codecs.open(self._path, 'r', encoding=encoding) as f:
                return f.read()

        def write_text(self, content, encoding='utf-8'):
            import codecs
            with codecs.open(self._path, 'w', encoding=encoding) as f:
                f.write(content)

# Fix encoding for Windows
if sys.platform == 'win32':
    import os
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    if sys.version_info[0] < 3:
        import codecs as codecs_module
        sys.stdout = codecs_module.getwriter('utf-8')(sys.stdout)
        sys.stderr = codecs_module.getwriter('utf-8')(sys.stderr)
    else:
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

def create_batch_template(script_name, description=""):
    """
    创建 Batch 脚本模板

    Args:
        script_name: 脚本名称（不含扩展名）
        description: 脚本描述
    """
    template = """@echo off
REM ============================================
REM {name}.bat
REM {desc}
REM 创建时间: {time}
REM ============================================

REM 设置代码页为 UTF-8
chcp 65001 >nul 2>&1

REM 获取脚本所在目录
set "SCRIPT_DIR=%~dp0"
set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

REM ============================================
REM 主程序入口
REM ============================================

echo 脚本开始执行...

REM TODO: 在这里添加脚本逻辑

echo 脚本执行完成！
pause
""".format(
        name=script_name,
        desc=description or '请添加脚本描述',
        time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    )
    return template

def create_shell_template(script_name, description=""):
    """
    创建 Shell 脚本模板

    Args:
        script_name: 脚本名称（不含扩展名）
        description: 脚本描述
    """
    # 使用字符串拼接避免 format 与 shell 语法冲突
    template = """#!/bin/bash
# ============================================
# """ + script_name + """.sh
# """ + (description or '请添加脚本描述') + """
# 创建时间: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """
# ============================================

# 严格模式
set -euo pipefail

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ============================================
# 颜色定义
# ============================================
RED='\\033[0;31m'
GREEN='\\033[0;32m'
YELLOW='\\033[1;33m'
BLUE='\\033[0;34m'
NC='\\033[0m' # No Color

# ============================================
# 日志函数
# ============================================
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# ============================================
# 主程序入口
# ============================================
main() {
    log_info "脚本开始执行..."

    # TODO: 在这里添加脚本逻辑

    log_info "脚本执行完成！"
}

# 执行主程序
main "$@"
"""
    return template

def create_python_template(script_name, description="", python_version="3"):
    """
    创建 Python 脚本模板

    Args:
        script_name: 脚本名称（不含扩展名）
        description: 脚本描述
        python_version: Python 版本 ("2" 或 "3")
    """
    if python_version == "2":
        # Build Python 2 template with string concatenation to avoid quote conflicts
        template = u"#!/usr/bin/env python\n"
        template += u"# -*- coding: utf-8 -*-\n"
        template += u"\"\"\"\n"
        template += u"{name}.py\n"
        template += u"{desc}\n"
        template += u"创建时间: {time}\n"
        template += u"Python 版本: 2.x\n"
        template += u"\"\"\"\n"
        template += u"\n"
        template += u"from __future__ import print_function\n"
        template += u"import os\n"
        template += u"import sys\n"
        template += u"\n"
        template += u"# 获取脚本所在目录\n"
        template += u"SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))\n"
        template += u"\n"
        template += u"\n"
        template += u"def main():\n"
        template += u"    \"\"\"主函数\"\"\"\n"
        template += u"    print(\"脚本开始执行...\")\n"
        template += u"\n"
        template += u"    # TODO: 在这里添加脚本逻辑\n"
        template += u"\n"
        template += u"    print(\"脚本执行完成！\")\n"
        template += u"\n"
        template += u"\n"
        template += u"if __name__ == '__main__':\n"
        template += u"    main()\n"
        template = template.format(
            name=script_name,
            desc=description or u'请添加脚本描述',
            time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
    else:
        # Build Python 3 template with string concatenation to avoid quote conflicts
        template = u"#!/usr/bin/env python\n"
        template += u"# -*- coding: utf-8 -*-\n"
        template += u"\"\"\"\n"
        template += u"{desc}\n"
        template += u"创建时间: {time}\n"
        template += u"Python 版本: 3.x\n"
        template += u"\"\"\"\n"
        template += u"\n"
        template += u"from __future__ import print_function\n"
        template += u"import os\n"
        template += u"import sys\n"
        template += u"\n"
        template += u"try:\n"
        template += u"    from pathlib import Path\n"
        template += u"except ImportError:\n"
        template += u"    # Python 2 fallback\n"
        template += u"    class Path(object):\n"
        template += u"        def __init__(self, path):\n"
        template += u"            self._path = str(path)\n"
        template += u"        @property\n"
        template += u"        def parent(self):\n"
        template += u"            return Path(os.path.dirname(self._path))\n"
        template += u"        def __truediv__(self, other):\n"
        template += u"            return Path(os.path.join(self._path, str(other)))\n"
        template += u"        def __str__(self):\n"
        template += u"            return self._path\n"
        template += u"        def exists(self):\n"
        template += u"            return os.path.exists(self._path)\n"
        template += u"        def is_dir(self):\n"
        template += u"            return os.path.isdir(self._path)\n"
        template += u"        def is_file(self):\n"
        template += u"            return os.path.isfile(self._path)\n"
        template += u"        def iterdir(self):\n"
        template += u"            if os.path.isdir(self._path):\n"
        template += u"                return [Path(os.path.join(self._path, f)) for f in os.listdir(self._path)]\n"
        template += u"            return []\n"
        template += u"        def mkdir(self, parents=False, exist_ok=False):\n"
        template += u"            if not self._path:\n"
        template += u"                return\n"
        template += u"            if os.path.exists(self._path) and exist_ok:\n"
        template += u"                return\n"
        template += u"            if parents:\n"
        template += u"                os.makedirs(self._path)\n"
        template += u"            else:\n"
        template += u"                os.mkdir(self._path)\n"
        template += u"        def resolve(self):\n"
        template += u"            return Path(os.path.abspath(self._path))\n"
        template += u"        @property\n"
        template += u"        def stem(self):\n"
        template += u"            return os.path.splitext(os.path.basename(self._path))[0]\n"
        template += u"        @property\n"
        template += u"        def name(self):\n"
        template += u"            return os.path.basename(self._path)\n"
        template += u"        @property\n"
        template += u"        def suffix(self):\n"
        template += u"            return os.path.splitext(self._path)[1]\n"
        template += u"        def stat(self):\n"
        template += u"            return os.stat(self._path)\n"
        template += u"        def read_text(self, encoding='utf-8'):\n"
        template += u"            import codecs\n"
        template += u"            with codecs.open(self._path, 'r', encoding=encoding) as f:\n"
        template += u"                return f.read()\n"
        template += u"        def write_text(self, content, encoding='utf-8'):\n"
        template += u"            import codecs\n"
        template += u"            with codecs.open(self._path, 'w', encoding=encoding) as f:\n"
        template += u"                f.write(content)\n"
        template += u"\n"
        template += u"# 获取脚本所在目录\n"
        template += u"SCRIPT_DIR = Path(__file__).parent.resolve()\n"
        template += u"\n"
        template += u"\n"
        template += u"def main():\n"
        template += u"    \"\"\"\n"
        template += u"    主函数\n"
        template += u"\n"
        template += u"    Returns:\n"
        template += u"        退出码 (0 表示成功)\n"
        template += u"    \"\"\"\n"
        template += u"    print(\"脚本开始执行...\")\n"
        template += u"\n"
        template += u"    # TODO: 在这里添加脚本逻辑\n"
        template += u"\n"
        template += u"    print(\"脚本执行完成！\")\n"
        template += u"    return 0\n"
        template += u"\n"
        template += u"\n"
        template += u"if __name__ == '__main__':\n"
        template += u"    sys.exit(main())\n"
        template = template.format(
            desc=description or u'请添加脚本描述',
            time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
    return template

def create_script(script_type, script_name, description=""):
    """
    创建脚本文件

    Args:
        script_type: 脚本类型 (batch/shell/python2/python3)
        script_name: 脚本名称（不含扩展名）
        description: 脚本描述

    Returns:
        创建的脚本文件路径
    """
    # 确定目录和扩展名
    type_config = {
        'batch': ('scripts/batch', '.bat', create_batch_template),
        'shell': ('scripts/shell', '.sh', create_shell_template),
        'python2': ('scripts/python2', '.py', lambda n, d: create_python_template(n, d, "2")),
        'python3': ('scripts/python3', '.py', lambda n, d: create_python_template(n, d, "3")),
    }

    if script_type not in type_config:
        raise ValueError("不支持的脚本类型: {}".format(script_type))

    dir_name, ext, template_func = type_config[script_type]
    script_dir = PROJECT_ROOT / dir_name
    script_dir.mkdir(parents=True, exist_ok=True)

    script_path = script_dir / "{}{}".format(script_name, ext)

    # 检查文件是否已存在
    if script_path.exists():
        raise FileExistsError("脚本文件已存在: {}".format(script_path))

    # 生成模板内容
    content = template_func(script_name, description)

    # 写入文件
    if sys.version_info[0] >= 3:
        with open(str(script_path), 'w', encoding='utf-8') as f:
            f.write(content)
    else:
        import codecs
        with codecs.open(str(script_path), 'w', encoding='utf-8') as f:
            f.write(content)

    # 设置可执行权限（Unix 系统）
    if script_type in ['shell', 'python2', 'python3']:
        os.chmod(script_path, 0o755)

    return script_path

def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='ScriptCollection 脚本模板生成器')
    parser.add_argument('type', choices=['batch', 'shell', 'python2', 'python3'],
                        help='脚本类型')
    parser.add_argument('name', help='脚本名称（不含扩展名）')
    parser.add_argument('--description', '-d', help='脚本描述', default="")

    args = parser.parse_args()

    try:
        script_path = create_script(args.type, args.name, args.description)
        print(u"✅ 脚本模板已创建: {}".format(script_path.relative_to(PROJECT_ROOT)))
        return 0
    except Exception as e:
        print(u"❌ 创建失败: {}".format(e))
        return 1

if __name__ == '__main__':
    sys.exit(main())
