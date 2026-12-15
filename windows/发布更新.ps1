# 发布更新包（在自己电脑的源码目录里跑，不是给最终用户用的）
# 做三件事：打包 -> 生成 updates/latest.json -> 传到 GitHub 仓库
#
# 用法：
#   .\发布更新.ps1 -Ver 1.6.9 -Notes "修了xxx","加了yyy" -Token ghp_xxx
#   .\发布更新.ps1 -Ver 1.6.9 -Notes "..." -NoUpload      # 只在本地出包
# 包内结构（面板一键升级就是按这个约定解包覆盖的）：
#   app\  manual\  README.md  RELEASE.md  VERSION  一键更新.ps1

[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)][string]$Ver,
  [string[]]$Notes = @(),
  [string]$Src = "",
  [string]$Repo = "",
  [string]$Token = "",
  [string]$Path = "windows/updates",
  [string]$Branch = "main",
  [string]$Out = "",
  [switch]$NoUpload
)

$ErrorActionPreference = "Stop"
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $Src) {
  if (Test-Path (Join-Path $Here "app\kbpanel.py")) { $Src = $Here }
  elseif (Test-Path (Join-Path $Here "windows\app\kbpanel.py")) { $Src = Join-Path $Here "windows" }
  else { throw "找不到源码目录（要含 app\kbpanel.py），用 -Src 指定" }
}
if (-not $Out) { $Out = Join-Path $Here "dist" }
New-Item -ItemType Directory -Force -Path $Out | Out-Null
# 清单单独放 windows\updates\，包放 windows\dist\（仓库里这两个目录就是 Windows 的全部产物）
$ManDir = Join-Path $Here "updates"
New-Item -ItemType Directory -Force -Path $ManDir | Out-Null

# 版本号写回源码，避免包里的版本和清单对不上
$appPy = Join-Path $Src "app\kbpanel.py"
$txt = Get-Content -Raw -Encoding UTF8 $appPy
$txt = [regex]::Replace($txt, 'APP_VER\s*=\s*"[^"]*"', ('APP_VER = "{0}"' -f $Ver), 1)
Set-Content -Path $appPy -Value $txt -Encoding UTF8 -NoNewline
Set-Content -Path (Join-Path $Src "VERSION") -Value $Ver -Encoding UTF8 -NoNewline

$name = "kbconsole-$Ver.zip"
$zipPath = Join-Path $Out $name
if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
$stage = Join-Path $Out ("stage-" + $Ver)
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Force -Path $stage | Out-Null

foreach ($n in @("app", "manual")) {
  $p = Join-Path $Src $n
  if (Test-Path $p) { Copy-Item $p (Join-Path $stage $n) -Recurse -Force }
}
foreach ($n in @("README.md", "RELEASE.md", "VERSION", "一键更新.ps1")) {
  $p = Join-Path $Src $n
  if (Test-Path $p) { Copy-Item $p (Join-Path $stage $n) -Force }
}
Get-ChildItem $stage -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
Get-ChildItem $stage -Recurse -Include "*.pyc" | Remove-Item -Force

Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $zipPath -CompressionLevel Optimal
$sha = (Get-FileHash -Path $zipPath -Algorithm SHA256).Hash.ToLower()
$size = (Get-Item $zipPath).Length
Remove-Item $stage -Recurse -Force

$manifest = [ordered]@{
  ver    = $Ver
  date   = (Get-Date -Format "yyyy-MM-dd")
  file   = $name
  size   = $size
  sha256 = $sha
  notes  = $Notes
  hint   = "升级只替换 app\ 与 manual\，docs\ data\ backups\ 不动；失败会自动回滚"
}
$manPath = Join-Path $ManDir "latest.json"
$manifest | ConvertTo-Json -Depth 5 | Set-Content -Path $manPath -Encoding UTF8

Write-Host ("包：{0}（{1:N1} KB，sha256 {2}…）" -f $zipPath, ($size / 1KB), $sha.Substring(0, 16)) -ForegroundColor Green
Write-Host ("清单：{0}" -f $manPath) -ForegroundColor Green
if ($Notes.Count) { Write-Host "更新内容：" -ForegroundColor Gray; $Notes | ForEach-Object { Write-Host "  · $_" } }

if ($NoUpload) { Write-Host "按要求没上传（-NoUpload）" -ForegroundColor Yellow; exit 0 }
if (-not $Repo) { Write-Host "没给 -Repo，跳过上传；要上传就补 -Repo owner/repo -Token xxx" -ForegroundColor Yellow; exit 0 }
if (-not $Token) { Write-Host "没给 -Token，跳过上传（私有仓库必须带）" -ForegroundColor Yellow; exit 0 }

function Put-File($rel, $bytes, $msg) {
  $api = "https://api.github.com/repos/$Repo/contents/$rel"
  $hdr = @{ Authorization = "Bearer $Token"; "User-Agent" = "kb-release"; Accept = "application/vnd.github+json" }
  $shaExisting = $null
  try {
    $cur = Invoke-RestMethod -Uri ("$api`?ref=$Branch") -Headers $hdr -TimeoutSec 30
    $shaExisting = $cur.sha
  } catch { $shaExisting = $null }
  $body = @{
    message = $msg
    content = [Convert]::ToBase64String($bytes)
  }
  if ($Branch) { $body.branch = $Branch }
  if ($shaExisting) { $body.sha = $shaExisting }
  Invoke-RestMethod -Uri $api -Method Put -Headers $hdr -ContentType "application/json" `
    -Body ($body | ConvertTo-Json -Compress) -TimeoutSec 600 | Out-Null
}

Write-Host "上传 windows/dist/$name …" -ForegroundColor Gray
Put-File "windows/dist/$name" ([IO.File]::ReadAllBytes($zipPath)) "release: $Ver"
Write-Host "上传 $Path/latest.json …" -ForegroundColor Gray
Put-File "$Path/latest.json" ([IO.File]::ReadAllBytes($manPath)) "release: $Ver latest.json"

# 兼容镜像：1.6.8 及更早的客户端把目录写死成 updates，同步一份过去
if ($Path -ne "updates") {
  Write-Host "同步兼容镜像 updates/ …" -ForegroundColor DarkGray
  try {
    Put-File "updates/$name" ([IO.File]::ReadAllBytes($zipPath)) "legacy mirror: $Ver"
    Put-File "updates/latest.json" ([IO.File]::ReadAllBytes($manPath)) "legacy mirror: $Ver latest.json"
  } catch {
    Write-Host "兼容镜像同步失败（不影响正式发布）：$($_.Exception.Message)" Yellow
  }
}

# 安装包（全量，含 install 脚本与 seed-docs）给 kb-bootstrap.ps1 在新机器上自动装
$insName = "kbconsole-installer-$Ver.zip"
$PkgDir = Join-Path $Here "packages"      # 安装包必须放这里：dist/ 被 .gitignore 忽略
New-Item -ItemType Directory -Force -Path $PkgDir | Out-Null
$insPath = Join-Path $PkgDir $insName
if (Test-Path $insPath) { Remove-Item $insPath -Force }
$stage2 = Join-Path $env:TEMP ("ins-" + $Ver + "-" + (Get-Date -Format "HHmmss"))
if (Test-Path $stage2) { Remove-Item $stage2 -Recurse -Force }
New-Item -ItemType Directory -Force -Path $stage2 | Out-Null
foreach ($n in @("app", "manual", "seed-docs", "tools", "share-client", "ext")) {
  $p = Join-Path $Src $n
  if (Test-Path $p) { Copy-Item $p (Join-Path $stage2 $n) -Recurse -Force }
}
foreach ($n in @("install.bat", "install.ps1", "install-online.ps1", "install-offline.ps1",
                 "uninstall.ps1", "连接知识库共享.hta", "README.md", "RELEASE.md", "VERSION", "一键更新.ps1")) {
  $p = Join-Path $Src $n
  if (Test-Path $p) { Copy-Item $p (Join-Path $stage2 $n) -Force }
}
Get-ChildItem $stage2 -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
Get-ChildItem $stage2 -Recurse -Include "*.pyc" | Remove-Item -Force
Compress-Archive -Path (Join-Path $stage2 "*") -DestinationPath $insPath -CompressionLevel Optimal
Remove-Item $stage2 -Recurse -Force
$insMan = [ordered]@{
  ver    = $Ver
  date   = (Get-Date -Format "yyyy-MM-dd")
  path   = "windows/packages"
  file   = $insName
  size   = (Get-Item $insPath).Length
  sha256 = (Get-FileHash -Path $insPath -Algorithm SHA256).Hash.ToLower()
  hint   = "全量安装包：kb-bootstrap.ps1 在新机器上自动下载解压并跑 install.bat /auto"
}
$insManPath = Join-Path $ManDir "installer.json"
$insMan | ConvertTo-Json -Depth 4 | Set-Content -Path $insManPath -Encoding UTF8
Get-ChildItem $PkgDir -File -Filter "kbconsole-installer-*.zip" | Sort-Object LastWriteTime -Descending |
  Select-Object -Skip 1 | ForEach-Object { Remove-Item $_.FullName -Force }
Write-Host "上传 windows/packages/$insName …" -ForegroundColor Gray
Put-File "windows/packages/$insName" ([IO.File]::ReadAllBytes($insPath)) "release: $Ver installer"
Write-Host "上传 $Path/installer.json …" -ForegroundColor Gray
Put-File "$Path/installer.json" ([IO.File]::ReadAllBytes($insManPath)) "release: $Ver installer.json"

# 只留最近 5 个升级包
$old = Get-ChildItem $Out -File -Filter "kbconsole-*.zip" | Where-Object { $_.Name -notmatch 'installer' } |
  Sort-Object LastWriteTime -Descending
if ($old.Count -gt 5) { $old | Select-Object -Skip 5 | ForEach-Object { Remove-Item $_.FullName -Force } }
Write-Host "完成：面板「检查更新」就能看到 $Ver 了" -ForegroundColor Green
