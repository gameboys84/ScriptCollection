@echo off
REM ============================================
REM dir_backup.bat
REM Backup directory with timestamp
REM 创建时间: 2026-06-17 15:30:25
REM
REM Usage:
REM   dir_backup.bat [source_dir] [backup_dir]
REM
REM Example:
REM   dir_backup.bat .\docs .\backup
REM ============================================

REM 设置代码页为 UTF-8
chcp 65001 >nul 2>&1

REM 获取脚本所在目录
set "SCRIPT_DIR=%~dp0"
set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

REM ============================================
REM 主程序入口
REM ============================================

echo ============================================
echo Directory Backup Tool
echo ============================================
echo.

REM 检查参数，如果没有提供则使用默认值
if "%~1"=="" (
    REM 使用默认源目录（scripts 目录）
    set "SOURCE_DIR=scripts"
) else (
    set "SOURCE_DIR=%~1"
)

if "%~2"=="" (
    REM 使用默认备份目录
    set "BACKUP_DIR=backup_test"
) else (
    set "BACKUP_DIR=%~2"
)

REM 检查源目录是否存在
if not exist "%SOURCE_DIR%" (
    echo Error: Source directory does not exist: %SOURCE_DIR%
    exit /b 1
)

REM 创建备份目录（如果不存在）
if not exist "%BACKUP_DIR%" (
    echo Creating backup directory: %BACKUP_DIR%
    mkdir "%BACKUP_DIR%"
)

REM 生成时间戳（使用 date 和 time）
REM 格式: YYYYMMDD_HHmmss
set "TIMESTAMP=%date:~0,4%%date:~5,2%%date:~8,2%_%time:~0,2%%time:~3,2%%time:~6,2%"
REM 替换时间中的冒号（如果小时小于10会有空格）
set "TIMESTAMP=%TIMESTAMP: =0%"
set "BACKUP_NAME=backup_%TIMESTAMP%"
set "BACKUP_PATH=%BACKUP_DIR%\%BACKUP_NAME%"

echo.
echo Source:      %SOURCE_DIR%
echo Backup to:   %BACKUP_PATH%
echo.

REM 执行备份（使用 xcopy）
echo Starting backup...
echo.

REM 创建备份目录
if not exist "%BACKUP_PATH%" mkdir "%BACKUP_PATH%"

REM 使用 xcopy 复制文件
echo Running xcopy...
xcopy "%SOURCE_DIR%\*" "%BACKUP_PATH%" /E /I /Y

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo Backup completed successfully!
    echo Backup location: %BACKUP_PATH%
    echo ========================================
) else (
    echo.
    echo Error: Backup failed with error code %errorlevel%
    exit /b 1
)

echo.
echo ============================================
exit /b 0
