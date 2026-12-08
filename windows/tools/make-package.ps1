#requires -Version 5.1
<#
    打发布包：dist\KBConsole-<版本>-online.zip 与 -offline.zip
    在线包不含 offline\ 运行时不超 1MB；离线包约 100MB。
    用 robocopy 拷阶段目录、tar 压缩，避开 260 字符长路径限制（知识库里有超长图片名）。
#>
param(
    [string]$Version = "1.5.2"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Dist = Join-Path $Root "dist"
New-Item -ItemType Directory -Force -Path $Dist | Out-Null

$Stage = Join-Path $env:TEMP ("kbpkg_" + [guid]::NewGuid().ToString("N").Substring(0, 6))
$OnlineStage = Join-Path $env:TEMP ("kbonline_" + [guid]::NewGuid().ToString("N").Substring(0, 6))
New-Item -ItemType Directory -Force -Path $Stage, $OnlineStage | Out-Null

$SkipDirs = @("_test", "_install_test", "dist", "__pycache__", ".git", "share-client")

function Invoke-Robocopy([string]$Src, [string]$Dst, [string[]]$Xd) {
    $rcArgs = @($Src, $Dst, "/E", "/NFL", "/NDL", "/NJH", "/NJS", "/NP", "/R:1", "/W:1")
    if ($Xd) { $rcArgs += "/XD"; $rcArgs += $Xd }
    & (Join-Path $env:SystemRoot "System32\robocopy.exe") @rcArgs | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy 失败：$Src -> $Dst ($LASTEXITCODE)" }
}

Invoke-Robocopy $Root $Stage $SkipDirs

# 在线包：踢掉 offline\ 运行时
Invoke-Robocopy $Stage $OnlineStage $null
Remove-Item (Join-Path $OnlineStage "offline") -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path (Join-Path $OnlineStage "offline") | Out-Null
Set-Content -Path (Join-Path $OnlineStage "offline\README.txt") -Encoding UTF8 -Value @"
这是在线包，没有 offline 运行时。
安装请运行 install-online.ps1（需要联网）。
离线部署请下载 KBConsole-$Version-offline.zip。
"@

function New-Zip([string]$Src, [string]$Out) {
    if (Test-Path $Out) { Remove-Item $Out -Force }
    & (Join-Path $env:SystemRoot "System32\tar.exe") -a -c -f $Out -C $Src .
    if ($LASTEXITCODE -ne 0) { throw "打包失败：$Out" }
}

$online = Join-Path $Dist "KBConsole-$Version-online.zip"
New-Zip $OnlineStage $online
Write-Host "在线包：$online  $('{0:N1} MB' -f ((Get-Item $online).Length / 1MB))" -ForegroundColor Green

# 离线包：去掉重复的 python-embed.zip
Remove-Item (Join-Path $Stage "offline\python-embed.zip") -Force -ErrorAction SilentlyContinue
$offline = Join-Path $Dist "KBConsole-$Version-offline.zip"
New-Zip $Stage $offline
Write-Host "离线包：$offline  $('{0:N1} MB' -f ((Get-Item $offline).Length / 1MB))" -ForegroundColor Green

Remove-Item $Stage -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item $OnlineStage -Recurse -Force -ErrorAction SilentlyContinue
Write-Host "完成，产物在 $Dist" -ForegroundColor Cyan