@echo off
REM ============================================
REM test_hello_world.bat
REM hello_world.bat 的简单测试
REM ============================================

echo 开始测试 hello_world.bat...

REM 检查脚本是否存在
if not exist "%~dp0..\examples\batch\hello_world.bat" (
    echo [FAIL] hello_world.bat 不存在
    exit /b 1
)

echo [PASS] hello_world.bat 存在

REM 运行脚本（仅检查是否能启动）
REM 注意：hello_world.bat 包含 pause，在非交互环境下会阻塞
REM 这里只做存在性检查

echo 测试完成！
exit /b 0
