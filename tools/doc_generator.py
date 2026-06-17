#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ScriptCollection 文档生成器

自动扫描脚本文件，提取注释和文档字符串，生成 Markdown 格式文档
"""

from __future__ import print_function
import os
import sys
import json
import re
from datetime import datetime

# Fix encoding for Python 2 on Windows
if sys.version_info[0] < 3:
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout)
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr)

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
            import codecs
            with codecs.open(self._path, 'r', encoding=encoding) as f:
                return f.read()

        def write_text(self, content, encoding='utf-8'):
            import codecs
            with codecs.open(self._path, 'w', encoding=encoding) as f:
                f.write(content)

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "settings.json"
DOCS_DIR = PROJECT_ROOT / "docs"

def load_config():
    """加载项目配置"""
    if sys.version_info[0] >= 3:
        with open(str(CONFIG_PATH), 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        with open(str(CONFIG_PATH), 'r') as f:
            return json.load(f)

def extract_python_docstring(file_path):
    """
    提取 Python 脚本的模块级文档字符串

    Args:
        file_path: Python 文件路径

    Returns:
        文档字符串内容
    """
    try:
        if sys.version_info[0] >= 3:
            with open(str(file_path), 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            import codecs
            with codecs.open(str(file_path), 'r', encoding='utf-8') as f:
                content = f.read()

        # 查找模块级 docstring
        pattern = r'^("""|\'\'\')(.*?)\1'
        match = re.search(pattern, content, re.MULTILINE | re.DOTALL)

        if match:
            return match.group(2).strip()
        return None

    except Exception as e:
        return "⚠️ 读取失败: {}".format(e)

def extract_shell_comments(file_path):
    """
    提取 Shell 脚本的头部注释

    Args:
        file_path: Shell 文件路径

    Returns:
        注释内容
    """
    try:
        if sys.version_info[0] >= 3:
            with open(str(file_path), 'r', encoding='utf-8') as f:
                lines = f.readlines()
        else:
            import codecs
            with codecs.open(str(file_path), 'r', encoding='utf-8') as f:
                lines = f.readlines()

        comments = []
        in_header = True

        for line in lines:
            stripped = line.strip()

            # 跳过 shebang
            if stripped.startswith('#!'):
                continue

            # 收集注释行
            if stripped.startswith('#'):
                # 移除 # 符号和空格
                comment = stripped.lstrip('#').strip()
                if comment:
                    comments.append(comment)
            elif stripped and in_header:
                # 遇到非注释行，停止收集
                break

        return '\n'.join(comments) if comments else None

    except Exception as e:
        return "⚠️ 读取失败: {}".format(e)

def extract_batch_comments(file_path):
    """
    提取 Batch 脚本的头部注释

    Args:
        file_path: Batch 文件路径

    Returns:
        注释内容
    """
    try:
        if sys.version_info[0] >= 3:
            with open(str(file_path), 'r', encoding='utf-8') as f:
                lines = f.readlines()
        else:
            import codecs
            with codecs.open(str(file_path), 'r', encoding='utf-8') as f:
                lines = f.readlines()

        comments = []

        for line in lines:
            stripped = line.strip()

            # 收集 REM 注释和 :: 注释
            if stripped.upper().startswith('REM') or stripped.startswith('::'):
                comment = stripped
                if stripped.upper().startswith('REM'):
                    comment = stripped[3:].strip()
                elif stripped.startswith('::'):
                    comment = stripped[2:].strip()

                if comment:
                    comments.append(comment)
            elif stripped:
                break

        return '\n'.join(comments) if comments else None

    except Exception as e:
        return "⚠️ 读取失败: {}".format(e)

def extract_metadata(file_path, script_type):
    """
    提取脚本元数据

    Args:
        file_path: 脚本路径
        script_type: 脚本类型

    Returns:
        元数据字典
    """
    metadata = {
        'filename': file_path.name,
        'type': script_type,
        'size': file_path.stat().st_size,
        'modified': datetime.fromtimestamp(file_path.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
        'description': None
    }

    if script_type in ['python2', 'python3']:
        metadata['description'] = extract_python_docstring(file_path)
    elif script_type == 'shell':
        metadata['description'] = extract_shell_comments(file_path)
    elif script_type == 'batch':
        metadata['description'] = extract_batch_comments(file_path)

    return metadata

def generate_script_doc(metadata, output_dir):
    """
    为单个脚本生成文档

    Args:
        metadata: 脚本元数据
        output_dir: 输出目录
    """
    script_name = Path(metadata['filename']).stem
    # 添加 AutoGen_ 前缀以标识自动生成的文档
    doc_path = output_dir / "AutoGen_{}.md".format(script_name)

    content = """# {script_name}

**类型**: {type}
**文件名**: {filename}
**大小**: {size} 字节
**修改时间**: {modified}

## 描述

{description}

## 使用方法

<!-- 请补充使用方法 -->

## 示例

<!-- 请补充使用示例 -->

## 注意事项

<!-- 请补充注意事项 -->

---
*本文档由 ScriptCollection 文档生成器自动生成*
""".format(
        script_name=script_name,
        type=metadata['type'].upper(),
        filename=metadata['filename'],
        size=metadata['size'],
        modified=metadata['modified'],
        description=metadata['description'] or '暂无描述'
    )

    if sys.version_info[0] >= 3:
        with open(str(doc_path), 'w', encoding='utf-8') as f:
            f.write(content)
    else:
        import codecs
        with codecs.open(str(doc_path), 'w', encoding='utf-8') as f:
            f.write(content)

    return doc_path

def generate_index(all_metadata):
    """
    生成索引文档

    Args:
        all_metadata: 所有脚本的元数据
    """
    index_path = DOCS_DIR / "README.md"

    content = """# ScriptCollection 文档索引

> 自动生成于 {}

## 目录

""".format(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    for script_type, scripts in all_metadata.items():
        if not scripts:
            continue

        content += "### {} 脚本\n\n".format(script_type.upper())
        content += "| 脚本 | 描述 |\n"
        content += "|------|------|\n"

        for metadata in scripts:
            script_name = Path(metadata['filename']).stem
            description = metadata['description'] or '暂无描述'
            # 截取第一行作为简短描述
            short_desc = description.split('\n')[0][:50]
            # 链接到 AutoGen_ 前缀的文件
            content += "| [{}](AutoGen_{}.md) | {} |\n".format(script_name, script_name, short_desc)

        content += "\n"

    # Ensure content is unicode
    if isinstance(content, bytes):
        content = content.decode('utf-8')

    if sys.version_info[0] >= 3:
        with open(str(index_path), 'w', encoding='utf-8') as f:
            f.write(content)
    else:
        import codecs
        with codecs.open(str(index_path), 'w', encoding='utf-8') as f:
            f.write(content)

    return index_path

def generate_docs(script_type=None, script_name=None):
    """
    生成文档

    Args:
        script_type: 可选，指定脚本类型
        script_name: 可选，指定脚本名称
    """
    config = load_config()
    scripts_dir = PROJECT_ROOT / config["directories"]["scripts"]

    # 确保文档目录存在
    DOCS_DIR.mkdir(exist_ok=True)

    all_metadata = {}

    # 确定要处理的类型
    types_to_process = [script_type] if script_type else config["script_types"].keys()

    for stype in types_to_process:
        if stype not in config["script_types"]:
            print(u"⚠️  未知脚本类型: {}".format(stype))
            continue

        type_dir = scripts_dir / stype
        if not type_dir.exists():
            all_metadata[stype] = []
            continue

        # 获取该类型的所有脚本
        extensions = config["script_types"][stype]["extensions"]
        scripts = []

        for ext in extensions:
            scripts.extend(type_dir.glob("*{}".format(ext)))

        scripts = sorted(scripts)

        # 如果指定了脚本名称，只处理该脚本
        if script_name:
            scripts = [s for s in scripts if s.name == script_name or s.stem == script_name]

        # 提取元数据并生成文档
        type_metadata = []

        for script in scripts:
            print(u"正在生成文档: {}".format(script.name))

            metadata = extract_metadata(script, stype)
            type_metadata.append(metadata)

            # 生成单个脚本文档
            generate_script_doc(metadata, DOCS_DIR)

        all_metadata[stype] = type_metadata

    # 生成索引
    generate_index(all_metadata)

    print(u"\n文档生成完成！")
    print(u"   文档目录: {}".format(DOCS_DIR))

    return 0

def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='ScriptCollection 文档生成器')
    parser.add_argument('--type', '-t', help='指定脚本类型 (batch/shell/python2/python3)')
    parser.add_argument('--script', '-s', help='指定脚本名称')
    parser.add_argument('--list', '-l', action='store_true', help='列出所有脚本')

    args = parser.parse_args()

    if args.list:
        config = load_config()
        scripts_dir = PROJECT_ROOT / config["directories"]["scripts"]

        print(u"📜 项目中的脚本:")
        for stype in config["script_types"]:
            type_dir = scripts_dir / stype
            if type_dir.exists():
                scripts = list(type_dir.iterdir())
                if scripts:
                    print(u"\n  {}:".format(stype.upper()))
                    for script in scripts:
                        if script.is_file():
                            print(u"    - {}".format(script.name))
        return 0

    return generate_docs(args.type, args.script)

if __name__ == '__main__':
    sys.exit(main())

