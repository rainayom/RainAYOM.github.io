#requires -Version 5.1
<#
    卸载：停进程、删快捷方式，数据目录默认保留。
        .\uninstall.ps1              保留 data 与 docs
        .\uninstall.ps1 -Purge       连安装目录一起删（会二次确认）
#>
param(
    [string]$Dir = "$env:LOCALAPPDATA\KBConsole",
    [switch]$Purge,
    [switch]$Yes
)

$ErrorActionPreference = "SilentlyContinue"

Write-Host "运维知识库控制台 · 卸载" -ForegroundColor White
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" |
    Where-Object { $_.CommandLine -like "*$Dir*kbpanel.py*" } |
    ForEach-Object { Write-Host "停止进程 PID $($_.ProcessId)"; Stop-Process -Id $_.ProcessId -Force }
Start-Sleep -Milliseconds 500

$StartMenu = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\运维知识库控制台.lnk"
$Desktop = Join-Path ([Environment]::GetFolderPath("Desktop")) "运维知识库.lnk"
foreach ($f in @($StartMenu, $Desktop, (Join-Path $Dir "运维知识库控制台.lnk"))) {
    if (Test-Path $f) { Remove-Item $f -Force; Write-Host "删除 $f" }
}

try {
    $k = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
    if ((Get-ItemProperty $k -Name KBPanel -ErrorAction SilentlyContinue)) {
        Remove-ItemProperty $k -Name KBPanel
        Write-Host "已移除开机自启项"
    }
} catch { }

if ($Purge) {
    if (-not $Yes) {
        $ans = Read-Host "会删除 $Dir 里的全部文档、历史与密码，确认？输入 yes"
        if ($ans -ne "yes") { Write-Host "已取消删除，程序文件保留。" -ForegroundColor Yellow; exit 0 }
    }
    if (Test-Path $Dir) { Remove-Item $Dir -Recurse -Force; Write-Host "已删除 $Dir" }
} else {
    Write-Host "已保留 $Dir（文档、历史、配置都在），需要彻底删除请加 -Purge" -ForegroundColor Gray
}
Write-Host "卸载完成" -ForegroundColor Green