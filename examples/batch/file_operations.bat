@echo off
REM ============================================
REM file_operations.bat
REM 示例：文件操作
REM 演示常见的文件操作命令
REM ============================================

REM 设置代码页为 UTF-8
chcp 65001 >nul 2>&1

setlocal enabledelayedexpansion

echo ========================================
echo   文件操作示例
echo ========================================
echo.

REM 创建测试目录
set "TEST_DIR=%~dp0test_output"
if not exist "%TEST_DIR%" (
    mkdir "%TEST_DIR%"
    echo [创建] 测试目录: %TEST_DIR%
) else (
    echo [已存在] 测试目录: %TEST_DIR%
)

REM 创建测试文件
echo 这是一个测试文件 > "%TEST_DIR%\test1.txt"
echo 第二行内容 >> "%TEST_DIR%\test1.txt"
echo 第三行内容 >> "%TEST_DIR%\test1.txt"
echo [创建] 测试文件: test1.txt

REM 显示文件内容
echo.
echo --- 文件内容 ---
type "%TEST_DIR%\test1.txt"
echo.
echo --- 文件结束 ---

REM 复制文件
copy "%TEST_DIR%\test1.txt" "%TEST_DIR%\test2.txt" >nul
echo [复制] test1.txt -> test2.txt

REM 列出目录内容
echo.
echo --- 目录内容 ---
dir /b "%TEST_DIR%"
echo.

REM 清理
REM 如果要保留测试文件，请注释掉下面两行
REM del "%TEST_DIR%\*.txt" >nul 2>&1
REM rmdir "%TEST_DIR%" >nul 2>&1

echo 文件操作演示完成！
pause
