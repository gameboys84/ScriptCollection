#!/bin/bash
# ============================================
# test_system_info.sh
# system_info.sh 的简单测试
# ============================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

echo "开始测试 system_info.sh..."

# 检查脚本是否存在
SYSTEM_INFO_SCRIPT="${PROJECT_ROOT}/examples/shell/system_info.sh"

if [ ! -f "${SYSTEM_INFO_SCRIPT}" ]; then
    echo "[FAIL] system_info.sh 不存在"
    exit 1
fi

echo "[PASS] system_info.sh 存在"

# 检查脚本是否可执行
if [ ! -x "${SYSTEM_INFO_SCRIPT}" ]; then
    echo "[WARN] system_info.sh 没有执行权限"
    chmod +x "${SYSTEM_INFO_SCRIPT}"
    echo "[INFO] 已添加执行权限"
fi

# 运行脚本
echo "[INFO] 运行 system_info.sh..."
if bash "${SYSTEM_INFO_SCRIPT}"; then
    echo "[PASS] system_info.sh 执行成功"
else
    echo "[FAIL] system_info.sh 执行失败"
    exit 1
fi

echo "测试完成！"
exit 0
