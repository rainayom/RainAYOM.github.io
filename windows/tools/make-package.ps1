#requires -Version 5.1
<#
    打发布包：dist\KBConsole-<版本>-online.zip 与 -offline.zip
    在线包不含 offline\ 运行时不超 1MB；离线包约 100MB。
    用 robocopy 拷阶段目录、tar 压缩，避开 260 字符长路径限制（知识库里有超长图片名）。
#>
param(
    [string]$Version = "1.5.4"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Dist = Join-Path $Root "dist"
New-Item -ItemType Directory -Force -Path $Dist | Out-Null

$Stage = Join-Path $env:TEMP ("kbpkg_" + [guid]::NewGuid().ToString("N").Substring(0, 6))
$OnlineStage = Join-Path $env:TEMP ("kbonline_" + [guid]::NewGuid().ToString("N").Substring(0, 6))
New-Item -ItemType Directory -Force -Path $Stage, $OnlineStage | Out-Null

$SkipDirs = @("_test", "_install_test", "dist", "__pycache__", ".git")

# 所有 .ps1 统一补 UTF-8 BOM：install.bat 用 Windows PowerShell 5.1 跑 install.ps1，
# 5.1 读无 BOM 的 UTF-8 会按 GBK 解码，中文文件名（连接知识库共享.hta）会变乱码、Test-Path 失效。
function Repair-Bom([string]$Dir) {
    Get-ChildItem $Dir -Recurse -Include *.ps1 -ErrorAction SilentlyContinue | ForEach-Object {
        if ($_.FullName -match "\\offline\\|\\dist\\") { return }
        $bytes = [IO.File]::ReadAllBytes($_.FullName)
        if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) { return }
        $text = [Text.Encoding]::UTF8.GetString($bytes)
        [IO.File]::WriteAllText($_.FullName, $text, (New-Object Text.UTF8Encoding($true)))
        Write-Host "补 BOM：$($_.Name)"
    }
}
Repair-Bom $Root

if (-not (Test-Path (Join-Path $Root "连接知识库共享.hta"))) {
    throw "缺少 连接知识库共享.hta（先跑 tools\make-hta.ps1）"
}
if (-not (Test-Path (Join-Path $Root "share-client\client.src.hta"))) {
    throw "缺少 share-client\client.src.hta"
}

# 防呆：包里绝不能出现真实 GitHub PAT（上传脚本一度误放在 tools\ 下被打进了包）
$leak = Get-ChildItem $Root -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "\\offline\\|\\dist\\|\\site\\|\\__pycache__" -and $_.Extension -match '^\.(ps1|py|md|html|json|txt|bat|sh|yml|hta)$' } |
    Select-String -Pattern "github_pat_[A-Za-z0-9_]{20,}" -List
if ($leak) {
    throw ("打包中止：以下文件含真实 GitHub PAT，先移出项目目录`n" + (($leak | ForEach-Object { "  " + $_.Path }) -join "`n"))
}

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
    # 用 python zipfile 而不是 tar：tar 写中文名用本地编码且不打 UTF-8 标志位，
    # 换解压工具或非中文系统会解出乱码文件名。zipfile 会正确设置 UTF-8 标志。
    $py = Join-Path $Root "offline\runtime\python.exe"
    if (-not (Test-Path $py)) { $py = "python" }
    $zipScript = Join-Path $env:TEMP "kbpkg_zip.py"
    $code = @'
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for root, dirs, files in os.walk(src):
        for f in files:
            full = os.path.join(root, f)
            arc = os.path.relpath(full, src).replace(os.sep, "/")
            z.write(full, arc)
'@
    [IO.File]::WriteAllText($zipScript, $code, (New-Object Text.UTF8Encoding($false)))
    & $py $zipScript $Src $Out
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $Out)) { throw "打包失败：$Out" }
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