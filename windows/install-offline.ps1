#requires -Version 5.1
<#
    离线安装：不联网，用包内 offline\runtime（嵌入式 Python + 预装依赖）和 offline\wheels。
    用法：
        powershell -ExecutionPolicy Bypass -File .\install-offline.ps1
        powershell -ExecutionPolicy Bypass -File .\install-offline.ps1 -EnableSmb
#>
param(
    [string]$Dir = "$env:LOCALAPPDATA\KBConsole",
    [int]$SitePort = 8000,
    [int]$AdminPort = 8090,
    [switch]$EnableSmb,
    [switch]$NoStart,
    [switch]$NoShortcut
)

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$rt = Join-Path $here "offline\runtime\python.exe"
if (-not (Test-Path $rt)) {
    Write-Host "离线运行时缺失：$rt" -ForegroundColor Red
    Write-Host "这个包是在线包。请用 install-online.ps1，或下载带 offline 的离线包。" -ForegroundColor Yellow
    exit 1
}
$params = @{
    Dir       = $Dir
    SitePort  = $SitePort
    AdminPort = $AdminPort
    NoStart   = $NoStart
    NoShortcut = $NoShortcut
    Offline   = $true
}
if ($EnableSmb) { $params.EnableSmb = $true }
& (Join-Path $here "install.ps1") @params
