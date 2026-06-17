#!/bin/bash
# ============================================
# test_hello_world.sh
# hello_world.sh 的简单测试
# ============================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

echo "开始测试 hello_world.sh..."

# 检查脚本是否存在
HELLO_WORLD_SCRIPT="${PROJECT_ROOT}/examples/shell/hello_world.sh"

if [ ! -f "${HELLO_WORLD_SCRIPT}" ]; then
    echo "[FAIL] hello_world.sh 不存在"
    exit 1
fi

echo "[PASS] hello_world.sh 存在"

# 检查脚本是否可执行
if [ ! -x "${HELLO_WORLD_SCRIPT}" ]; then
    echo "[WARN] hello_world.sh 没有执行权限"
    chmod +x "${HELLO_WORLD_SCRIPT}"
    echo "[INFO] 已添加执行权限"
fi

# 运行脚本
echo "[INFO] 运行 hello_world.sh..."
if bash "${HELLO_WORLD_SCRIPT}"; then
    echo "[PASS] hello_world.sh 执行成功"
else
    echo "[FAIL] hello_world.sh 执行失败"
    exit 1
fi

echo "测试完成！"
exit 0
