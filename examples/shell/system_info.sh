#!/bin/bash
# ============================================
# system_info.sh
# 示例：系统信息收集
# 收集并显示系统相关信息
# ============================================

# 严格模式
set -euo pipefail

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# ============================================
# 颜色定义
# ============================================
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# ============================================
# 打印分隔线
# ============================================
print_separator() {
    echo "========================================"
}

# ============================================
# 打印标题
# ============================================
print_title() {
    echo -e "${CYAN}$1${NC}"
    print_separator
}

# ============================================
# 主程序入口
# ============================================
main() {
    echo ""
    print_title "系统信息收集报告"
    echo ""

    # 操作系统信息
    print_title "操作系统信息"
    if [ -f /etc/os-release ]; then
        cat /etc/os-release | grep -E '^(NAME|VERSION)=' | cut -d'"' -f2
    else
        uname -a
    fi
    echo ""

    # CPU 信息
    print_title "CPU 信息"
    if [ -f /proc/cpuinfo ]; then
        grep "model name" /proc/cpuinfo | head -1 | cut -d':' -f2 | xargs
        echo "CPU 核心数: $(nproc)"
    else
        sysctl -n machdep.cpu.brand_string 2>/dev/null || echo "无法获取 CPU 信息"
    fi
    echo ""

    # 内存信息
    print_title "内存信息"
    if command -v free &> /dev/null; then
        free -h
    else
        vm_stat 2>/dev/null || echo "无法获取内存信息"
    fi
    echo ""

    # 磁盘信息
    print_title "磁盘信息"
    df -h | grep -E '^/dev/' || df -h
    echo ""

    # 网络信息
    print_title "网络信息"
    echo "主机名: $(hostname)"
    if command -v ip &> /dev/null; then
        ip -br addr show 2>/dev/null | grep -v lo
    else
        ifconfig 2>/dev/null | grep "inet " || echo "无法获取网络接口信息"
    fi
    echo ""

    # 运行时间
    print_title "运行时间"
    if command -v uptime &> /dev/null; then
        uptime
    else
        echo "无法获取运行时间信息"
    fi
    echo ""

    # 当前登录用户
    print_title "当前登录用户"
    who | head -10
    echo ""

    print_separator
    echo -e "${GREEN}信息收集完成！${NC}"
    echo ""
}

# 执行主程序
main "$@"
