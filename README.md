# ScriptCollection

日常脚本收集项目，支持 Batch、Shell、Python2、Python3 等多种脚本类型的统一管理和测试。

## ✨ 特性

- ✅ **多语言支持**: Batch、Shell、Python2、Python3
- ✅ **统一运行**: 提供统一的脚本运行器，支持跨平台
- ✅ **自动测试**: 自动发现脚本并运行测试
- ✅ **文档生成**: 自动生成脚本文档
- ✅ **编码兼容**: 完美支持 Windows CMD/PowerShell 中文编码

---

## 🚀 快速开始

### 环境要求

- **操作系统**: Windows 10/11, Linux, macOS
- **Python**: 3.6+ (推荐)，兼容 Python 2.7
- **Git**: 最新版本

### Windows 环境配置

**CMD**:
```cmd
chcp 65001
```

**PowerShell 5.x**:
```powershell
chcp 65001
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"
```

**PowerShell 7.x+**: 默认支持 UTF-8，无需配置

详细配置指南请参阅：[docs/环境配置指南.md](docs/环境配置指南.md)

---

## 📁 项目结构

```
ScriptCollection/
├── config/              # 配置文件
│   └── settings.json    # 项目配置
├── scripts/             # 脚本源码（按类型分类）
│   ├── batch/           # Batch 脚本 (.bat, .cmd)
│   ├── shell/           # Shell 脚本 (.sh, .bash)
│   ├── python2/         # Python 2 脚本 (.py)
│   └── python3/         # Python 3 脚本 (.py)
├── tests/               # 测试文件
│   ├── batch/
│   ├── shell/
│   ├── python2/
│   └── python3/
├── templates/           # 脚本模板
├── examples/            # 示例脚本
│   ├── batch/
│   ├── shell/
│   ├── python2/
│   └── python3/
├── docs/                # 详细文档
│   ├── 环境配置指南.md
│   ├── 脚本测试与创建指南.md
│   └── 统一运行环境.md
├── tools/               # 工具脚本
│   ├── run_script.py    # 统一脚本运行器
│   ├── test_runner.py   # 测试运行器
│   ├── doc_generator.py # 文档生成器
│   ├── init_env.py      # 环境初始化工具
│   ├── setup_environment.py # 环境配置工具
│   └── script_templates.py # 脚本模板生成器
├── CLAUDE.md            # AI 快速了解文档
├── README.md            # 项目说明（本文档）
├── .gitignore           # Git 忽略规则
└── LICENSE              # 许可证 (MIT)
```

---

## 📚 功能模块

### 1. 脚本管理

| 功能 | 说明 | 命令 |
|------|------|------|
| 创建脚本 | 使用模板生成器创建新脚本 | `python tools/script_templates.py <type> <name> <desc>` |
| 运行脚本 | 统一运行器，自动识别脚本类型 | `python tools/run_script.py <script_path>` |
| 运行测试 | 自动发现并运行测试 | `python tools/test_runner.py` |
| 生成文档 | 自动生成脚本文档 | `python tools/doc_generator.py` |

### 2. 脚本类型

| 类型 | 扩展名 | 目录 | 说明 |
|------|--------|------|------|
| Batch | .bat, .cmd | scripts/batch/ | Windows 批处理脚本 |
| Shell | .sh, .bash | scripts/shell/ | Unix Shell 脚本 |
| Python2 | .py | scripts/python2/ | Python 2.x 脚本 |
| Python3 | .py | scripts/python3/ | Python 3.x 脚本 |

---

## 🔧 工具说明

### run_script.py - 统一脚本运行器

提供统一的脚本运行环境，避免环境差异导致的执行结果不同。

```bash
# 运行脚本
python tools/run_script.py scripts/python3/hello.py

# 列出所有脚本
python tools/run_script.py --list

# 查看环境信息
python tools/run_script.py --info
```

### test_runner.py - 测试运行器

自动发现脚本并运行测试，支持按类型过滤。

```bash
# 运行所有测试
python tools/test_runner.py

# 运行特定类型测试
python tools/test_runner.py --type python3

# 运行特定脚本测试
python tools/test_runner.py --script hello.py
```

### doc_generator.py - 文档生成器

自动提取脚本注释并生成 Markdown 格式文档。

```bash
# 生成所有文档
python tools/doc_generator.py

# 生成特定脚本文档
python tools/doc_generator.py --script scripts/python3/hello.py
```

### init_env.py - 环境初始化工具

检查并初始化项目运行环境。

```bash
# 检查环境状态
python tools/init_env.py --check

# 创建虚拟环境
python tools/init_env.py --create-venv

# 安装依赖
python tools/init_env.py --install-deps
```

---

## 📖 文档索引

| 文档 | 说明 | 适用人群 |
|------|------|---------|
| [README.md](README.md) | 项目说明和功能索引 | 所有人 |
| [CLAUDE.md](CLAUDE.md) | AI 快速了解文档 | AI/开发者 |
| [docs/环境配置指南.md](docs/环境配置指南.md) | 运行环境配置详解 | Windows 用户 |
| [docs/脚本测试与创建指南.md](docs/脚本测试与创建指南.md) | 脚本创建和测试指南 | 开发者 |
| [docs/统一运行环境.md](docs/统一运行环境.md) | 统一运行环境说明 | 开发者 |
| [docs/README.md](docs/README.md) | 文档索引 | 所有人 |

---

## 📝 脚本规范

### 文件头注释

所有脚本应包含文件头注释：

**Python 脚本:**
```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
脚本名称: script_name.py
描述: 脚本功能描述
作者: 作者名
创建日期: 2026-0-17
"""
```

**Batch 脚本:**
```batch
@echo off
chcp 65001 >nul 2>&1
REM ============================================
REM script_name.bat
REM 脚本描述
REM 创建时间: 2026-06-17
REM ============================================
```

**Shell 脚本:**
```bash
#!/bin/bash
# ============================================
# script_name.sh
# 脚本描述
# 创建时间: 2026-06-17
# ============================================
```

### 测试文件命名

- `test_<script_name>.py` - 推荐
- `<script_name>_test.py`

---

## 🎯 示例

项目提供了丰富的示例脚本，位于 `examples/` 目录：

- `examples/batch/` - Batch 脚本示例
- `examples/shell/` - Shell 脚本示例
- `examples/python2/` - Python 2 脚本示例
- `examples/python3/` - Python 3 脚本示例

---

## 📄 配置

项目配置位于 `config/settings.json`，可配置：
- 目录结构
- 脚本类型
- 测试参数
- 文档生成选项

环境配置位于 `config/environment.yml`，可配置：
- Python 版本
- 虚拟环境设置
- 环境变量

---

## ✅ 测试状态

### 功能测试结果

| 工具 | 状态 | 说明 |
|------|------|------|
| `run_script.py` | ✅ 通过 | 统一脚本运行器正常工作 |
| `test_runner.py` | ✅ 通过 | 测试运行器正常工作 |
| `doc_generator.py` | ✅ 通过 | 文档生成器正常工作 |
| `init_env.py` | ✅ 通过 | 环境初始化工具正常工作 |
| `setup_environment.py` | ✅ 通过 | 环境配置工具正常工作 |
| `script_templates.py` | ✅ 通过 | 脚本模板生成器正常工作 |

### 支持的脚本类型

| 类型 | 扩展名 | 测试状态 | 说明 |
|------|--------|---------|------|
| Python3 | .py | ✅ 完全支持 | 推荐使用 |
| Python2 | .py | ✅ 兼容 | 需要 Python 2.7 环境 |
| Shell | .sh, .bash | ✅ 完全支持 | 需要 Git Bash (Windows) |
| Batch | .bat, .cmd | ✅ 完全支持 | Windows 专用 |

### 环境要求

- **Python**: 3.6+ (推荐 3.8+)
- **操作系统**: Windows 10/11, Linux, macOS
- **Git**: 最新版本（用于 Shell 脚本支持）

---

## 🤝 贡献

欢迎提交 Pull Request 或 Issue！

---

## 📜 许可证

本项目采用 MIT 许可证，详见 [LICENSE](LICENSE) 文件。

---

*最后更新: 2026-06-17*
