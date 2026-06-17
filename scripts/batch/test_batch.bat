@echo off
REM ============================================
REM test_batch.bat
REM Batch test script
REM 创建时间: 2026-06-17 14:57:22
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
exit /b 0
