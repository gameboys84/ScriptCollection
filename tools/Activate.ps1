# ScriptCollection 环境激活脚本 (PowerShell)
# 使用方法: .\tools\Activate.ps1

$venvPath = Join-Path $PSScriptRoot '..' '.venv'
$activateScript = Join-Path $venvPath 'Scripts' 'Activate.ps1'

if (Test-Path $activateScript) {
    & $activateScript
    Write-Host "虚拟环境已激活" -ForegroundColor Green
    Write-Host "Python: $(python --version)" -ForegroundColor Cyan
} else {
    Write-Host "虚拟环境激活脚本不存在: $activateScript" -ForegroundColor Red
    Write-Host "请先运行: python tools/init_env.py --create-venv" -ForegroundColor Yellow
}
