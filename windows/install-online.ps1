#requires -Version 5.1
<#
    在线安装：自动找 Python、建虚拟环境、装 pystray/Pillow/MkDocs Material，然后启动。
    用法：
        powershell -ExecutionPolicy Bypass -File .\install-online.ps1
        powershell -ExecutionPolicy Bypass -File .\install-online.ps1 -EnableSmb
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
$params = @{
    Dir       = $Dir
    SitePort  = $SitePort
    AdminPort = $AdminPort
    NoStart   = $NoStart
    NoShortcut = $NoShortcut
}
if ($EnableSmb) { $params.EnableSmb = $true }
& (Join-Path $here "install.ps1") @params
