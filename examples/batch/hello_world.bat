@echo off
REM ============================================
REM hello_world.bat
REM 示例：显示 Hello World
REM 这是一个简单的 Batch 脚本示例
REM ============================================

REM 设置代码页为 UTF-8
chcp 65001 >nul 2>&1

echo.
echo ========================================
echo   Hello World!
echo ========================================
echo.
echo 当前日期和时间: %date% %time%
echo 当前目录: %cd%
echo.
echo 脚本执行完成！
pause
