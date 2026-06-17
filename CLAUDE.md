# ScriptCollection

日常脚本收集项目，支持 Batch、Shell、Python2、Python3 等多种脚本类型的统一管理和测试。

## 项目结构

```
ScriptCollection/
├── config/              # 配置文件 (settings.json, environment.yml)
├── scripts/             # 脚本源码 (batch/, shell/, python2/, python3/)
├── tests/               # 测试文件 (按类型分类)
├── templates/           # 脚本模板
├── examples/            # 示例脚本
├── docs/                # 详细文档
└── tools/               # 工具脚本
    ├── run_script.py    # 统一脚本运行器
    ├── test_runner.py   # 测试运行器
    ├── doc_generator.py # 文档生成器
    ├── init_env.py      # 环境初始化工具
    ├── setup_environment.py # 环境配置工具
    └── script_templates.py # 脚本模板生成器
```

## 快速命令

```bash
# 运行脚本
python tools/run_script.py <script_path>

# 运行测试
python tools/test_runner.py
python tools/test_runner.py --type python3
python tools/test_runner.py --script <name>

# 生成文档
python tools/doc_generator.py

# 环境检查
python tools/init_env.py --check
```

## 支持的语言

| 类型 | 扩展名 | 解释器 | 说明 |
|------|--------|--------|------|
| Batch | .bat, .cmd | cmd.exe | Windows 批处理 |
| Shell | .sh, .bash | bash/zsh/sh | Unix Shell 脚本 |
| Python2 | .py | python2 | Python 2.x 脚本 |
| Python3 | .py | python3 | Python 3.x 脚本 |

## 文档索引

- **项目入口**: `README.md`
- **文档索引**: `docs/README.md`
- **环境配置**: `docs/环境配置指南.md`
- **脚本指南**: `docs/脚本测试与创建指南.md`
- **运行环境**: `docs/统一运行环境.md`
- **开发指南**: `docs/操作指南.md`

## Windows 编码

- **CMD**: `chcp 65001`
- **PowerShell 5.x**: `chcp 65001` + `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8`
- **PowerShell 7.x+**: 默认 UTF-8

## 脚本规范

1. 文件编码: UTF-8
2. Python 脚本添加 `# -*- coding: utf-8 -*-`
3. Windows 兼容: 添加编码设置代码
4. 错误处理: 添加 try-except 块
5. 测试文件: `test_<script_name>.py`
