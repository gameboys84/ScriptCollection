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

## 测试状态 (2026-06-17)

✅ 所有功能测试通过
- run_script.py: 正常
- test_runner.py: 正常
- doc_generator.py: 正常
- init_env.py: 正常
- setup_environment.py: 正常
- script_templates.py: 正常

## 修复记录

1. **编码问题**: 移除工具脚本中的 Emoji 字符，添加 UTF-8 编码设置
2. **subprocess 编码**: 在 test_runner.py 中添加 encoding='utf-8' 参数
3. **路径计算**: 修复 test_environment.py 中的项目根目录计算

## 注意事项

- 当前环境默认 Python 是 2.7，建议使用 python3 命令
- 虚拟环境已创建在 .venv 目录
- 所有工具脚本已添加 UTF-8 编码支持

## 脚本规范

1. 文件编码: UTF-8
2. Python 脚本添加 `# -*- coding: utf-8 -*-`
3. Windows 兼容: 添加编码设置代码
4. 错误处理: 添加 try-except 块
5. 测试文件: `test_<script_name>.py`

# 权限与目录限制规则
1. 你被授予了本目录下的最高文件操作权限。
2. 当前的工作环境是Windows，默认命令行工具是cmd,你可以使用bash,cmd,powershell,python等所有工具，但必须在当前工作目录内执行。
3. 绝对禁止越权操作：你的所有查询、添加、删除、修改操作，必须严格限制在当前工作目录（ScriptCollection）及其子目录内。
4. 严禁使用 `cd ..` 或绝对路径去读取/修改其它目录或系统核心目录。
5. 在每次任务所有的修改完成之后，必须检查执行结果，如果出现错误，请立即修改，并再次检查，直到没有错误为止。如果错误次数过多，可以提出问题，寻求帮助。
6. 在首次开始对话前先说明自己对项目权限的了解，并按要求严格执行。
7. 测试和问题修复不用生成md文档，在对话的session里说明即可，不要生成无关的文档，用脚本自动生成的文档添加前缀AutoGen_，如果在测试文档生成功能后创建的临时文档，在测试完成后请删除。
