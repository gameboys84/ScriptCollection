#!/bin/bash
# ============================================
# sys_info.sh
# Display system information
# 创建时间: 2026-06-17 15:30:24
#
# Usage:
#   ./sys_info.sh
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
NC='\033[0m' # No Color

# ============================================
# 日志函数
# ============================================
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# ============================================
# 信息收集函数
# ============================================

get_os_info() {
    echo "Operating System:"
    if [ "$(uname)" == "Darwin" ]; then
        echo "  Name: macOS"
        echo "  Version: $(sw_vers -productVersion 2>/dev/null || echo 'N/A')"
    elif [ -f /etc/os-release ]; then
        source /etc/os-release
        echo "  Name: $NAME"
        echo "  Version: $VERSION"
    elif [ "$(uname)" == "MINGW64" ] || [ "$(uname)" == "MINGW32" ] || [ "$(uname)" == "MSYS" ]; then
        echo "  Name: Windows (Git Bash/MSYS2)"
        echo "  Version: $(uname -r)"
        echo "  Build: $(uname -v)"
    else
        echo "  Name: $(uname -s)"
        echo "  Version: $(uname -r)"
    fi
}

get_cpu_info() {
    echo "CPU Information:"
    if [ "$(uname)" == "Darwin" ]; then
        echo "  Model: $(sysctl -n machdep.cpu.brand_string 2>/dev/null || echo 'N/A')"
        echo "  Cores: $(sysctl -n hw.ncpu 2>/dev/null || echo 'N/A')"
    elif [ -f /proc/cpuinfo ]; then
        cpu_model=$(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | xargs)
        cpu_cores=$(grep -c ^processor /proc/cpuinfo)
        echo "  Model: $cpu_model"
        echo "  Cores: $cpu_cores"
    else
        # Windows/Git Bash - try systeminfo or wmic
        if command -v wmic &> /dev/null; then
            cpu_name=$(wmic cpu get Name /value 2>/dev/null | grep -oP '(?<=Name=).*' | head -1)
            cpu_cores=$(wmic cpu get NumberOfCores /value 2>/dev/null | grep -oP '(?<=NumberOfCores=).*' | head -1)
            echo "  Model: ${cpu_name:-N/A}"
            echo "  Cores: ${cpu_cores:-N/A}"
        else
            echo "  Model: N/A"
            echo "  Cores: N/A"
        fi
    fi
}

get_memory_info() {
    echo "Memory Information:"
    if [ "$(uname)" == "Darwin" ]; then
        total_mem=$(sysctl -n hw.memsize 2>/dev/null || echo 0)
        total_mem_gb=$((total_mem / 1024 / 1024 / 1024))
        echo "  Total: ${total_mem_gb} GB"
    elif [ -f /proc/meminfo ]; then
        total_mem=$(grep MemTotal /proc/meminfo | awk '{print $2}')
        total_mem_mb=$((total_mem / 1024))
        echo "  Total: ${total_mem_mb} MB"
        free_mem=$(grep MemFree /proc/meminfo | awk '{print $2}')
        free_mem_mb=$((free_mem / 1024))
        echo "  Free: ${free_mem_mb} MB"
    else
        # Windows/Git Bash - try wmic
        if command -v wmic &> /dev/null; then
            total_mem=$(wmic OS get TotalVisibleMemorySize /value 2>/dev/null | grep -oP '(?<=TotalVisibleMemorySize=).*' | head -1)
            free_mem=$(wmic OS get FreePhysicalMemory /value 2>/dev/null | grep -oP '(?<=FreePhysicalMemory=).*' | head -1)
            if [ -n "$total_mem" ]; then
                total_mem_mb=$((total_mem / 1024))
                echo "  Total: ${total_mem_mb} MB"
            else
                echo "  Total: N/A"
            fi
            if [ -n "$free_mem" ]; then
                free_mem_mb=$((free_mem / 1024))
                echo "  Free: ${free_mem_mb} MB"
            else
                echo "  Free: N/A"
            fi
        else
            echo "  Total: N/A"
            echo "  Free: N/A"
        fi
    fi
}

get_disk_info() {
    echo "Disk Information:"
    if [ "$(uname)" == "Darwin" ]; then
        echo "  Filesystem      Size  Used  Avail  Use%  Mounted on"
        df -h | grep -E '^/dev/' | while read line; do
            echo "  $line"
        done
    elif [ -d /mnt ] || [ -d /media ]; then
        echo "  Filesystem      Size  Used  Avail  Use%  Mounted on"
        df -h | grep -E '^/dev/' | while read line; do
            echo "  $line"
        done
    else
        # Windows/Git Bash - skip disk info to avoid hanging
        echo "  (Skipped on Windows/Git Bash to avoid timeout)"
    fi
}

get_python_info() {
    echo "Python Information:"
    if command -v python3 &> /dev/null; then
        echo "  Python3: $(python3 --version 2>&1)"
    elif command -v python &> /dev/null; then
        echo "  Python: $(python --version 2>&1)"
    else
        echo "  Python: Not installed"
    fi
}

get_git_info() {
    echo "Git Information:"
    if command -v git &> /dev/null; then
        echo "  Version: $(git --version)"
        if git rev-parse --is-inside-work-tree &> /dev/null; then
            echo "  Repository: Yes"
            echo "  Branch: $(git branch --show-current 2>/dev/null || git rev-parse --abbrev-ref HEAD)"
        else
            echo "  Repository: No"
        fi
    else
        echo "  Git: Not installed"
    fi
}

# ============================================
# 主程序入口
# ============================================
main() {
    echo "============================================================"
    echo "System Information Report"
    echo "============================================================"
    echo "Date: $(date)"
    echo "Hostname: $(hostname)"
    echo "============================================================"
    echo ""

    get_os_info
    echo ""
    get_cpu_info
    echo ""
    get_memory_info
    echo ""
    get_disk_info
    echo ""
    get_python_info
    echo ""
    get_git_info

    echo ""
    echo "============================================================"
    log_info "System information report completed"
    echo "============================================================"
}

# 执行主程序
main "$@"
