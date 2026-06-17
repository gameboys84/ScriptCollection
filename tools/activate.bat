@echo off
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
