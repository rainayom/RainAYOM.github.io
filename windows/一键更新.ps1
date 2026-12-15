# 一键更新（Windows 版运维知识库控制台）
# 用法：
#   .\一键更新.ps1                     # 查最新版并升级
#   .\一键更新.ps1 -Check              # 只看有没有新版
#   .\一键更新.ps1 -Token ghp_xxx      # 私有仓库需要 token
#   .\一键更新.ps1 -Force              # 版本号相同也重装一遍
# 说明：只替换 app\ 和 manual\（含 README/RELEASE），docs\ data\ backups\ 一律不动；
#       升级前的 app\ 自动备份到 data\_appbak\upd-*，新版本起不来会自动回滚。

[CmdletBinding()]
param(
  [string]$Repo = "",
  [string]$Token = "",
  [string]$Path = "windows/updates",
  [string]$Branch = "main",
  [switch]$Check,
  [switch]$Force
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$AppPy = Join-Path $Root "app\kbpanel.py"
$PyW = Join-Path $Root "runtime\pythonw.exe"
$Port = 8090
$LogFile = Join-Path $Root "data\update.log"

function Say($msg, $color = "Gray") { Write-Host $msg -ForegroundColor $color }
function Log($msg) {
  $line = "{0} [ps1] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $msg
  New-Item -ItemType Directory -Force -Path (Split-Path -Parent $LogFile) | Out-Null
  Add-Content -Path $LogFile -Value $line -Encoding UTF8
}

if (-not (Test-Path $AppPy)) { Say "没找到 $AppPy，请在安装目录里运行本脚本" Red; exit 1 }
if (-not $Repo) {
  $cfgFile = Join-Path $Root "data\config.json"
  if (Test-Path $cfgFile) {
    try {
      $cfg = Get-Content -Raw -Encoding UTF8 $cfgFile | ConvertFrom-Json
      $Repo = if ($cfg.update_repo) { $cfg.update_repo } else { $cfg.backup_repo }
      if (-not $Token) { $Token = if ($cfg.update_token) { $cfg.update_token } else { $cfg.backup_token } }
      if ($cfg.update_path) { $Path = $cfg.update_path }
      if ($cfg.update_branch) { $Branch = $cfg.update_branch }
      if ($cfg.admin_port) { $Port = [int]$cfg.admin_port }
    } catch { }
  }
}
if (-not $Repo) { Say "没有仓库地址：加 -Repo owner/repo" Red; exit 1 }

$script:curVer = (Select-String -Path $AppPy -Pattern 'APP_VER\s*=\s*"([\d.]+)"' |
  Select-Object -First 1).Matches.Groups[1].Value
Say "当前版本：$script:curVer   更新源：$Repo/$Path   分支：$Branch"

$hdr = @{ "User-Agent" = "kb-update-ps1"; "Accept" = "application/vnd.github.raw" }
if ($Token) { $hdr["Authorization"] = "Bearer $Token" }

Say "读取更新清单…"
$rawText = $null
$tried = @()
foreach ($p in @($Path, "windows/updates", "updates")) {
  if ($tried -contains $p) { continue }
  $tried += $p
  $api = "https://api.github.com/repos/$Repo/contents/$p/latest.json?ref=$Branch"
  try { $rawText = Invoke-RestMethod -Uri $api -Headers $hdr -TimeoutSec 40; $Path = $p; break } catch { }
}
if (-not $rawText) {
  Say "读不到 latest.json（试过 $($tried -join '、')）" Red
  Say "私有仓库记得带 -Token；仓库里要先有 windows/updates/latest.json（用 发布更新.ps1 生成并上传）" Yellow
  exit 1
}
$mani = if ($rawText -is [string]) { $rawText | ConvertFrom-Json } else { $rawText }
$newVer = [string]$mani.ver
Say ""
Say "远端最新：$newVer（$($mani.date)）"
if ($mani.notes) { Say "更新内容："; foreach ($n in $mani.notes) { Say "  · $n" } }

$isNewer = $false
try { $isNewer = ([version]$newVer) -gt ([version]$script:curVer) } catch { $isNewer = ($newVer -ne $script:curVer) }
if (-not $isNewer -and -not $Force) { Say ""; Say "已经是最新版本 $script:curVer，不用升" Green; exit 0 }
if ($Check) { Say ""; Say "有新版本 $newVer，跑 .\一键更新.ps1 就开始升级" Yellow; exit 0 }

$file = if ($mani.file) { $mani.file } else { "kbconsole-$newVer.zip" }
$work = Join-Path $env:TEMP ("kbupd-" + $newVer + "-" + (Get-Date -Format "HHmmss"))
New-Item -ItemType Directory -Force -Path $work | Out-Null
$zip = Join-Path $work $file
Say ""
Say "下载 $file（约 $([math]::Round(($mani.size/1MB),1)) MB）…"
$dl = "https://api.github.com/repos/$Repo/contents/$Path/$file`?ref=$Branch"
try {
  Invoke-WebRequest -Uri $dl -Headers $hdr -OutFile $zip -TimeoutSec 600
} catch {
  Say "下载失败：$($_.Exception.Message)" Red
  exit 1
}
$got = (Get-FileHash -Path $zip -Algorithm SHA256).Hash.ToLower()
if ($mani.sha256 -and $got -ne ([string]$mani.sha256).ToLower()) {
  Say "sha256 对不上（收到 $got），包可能没下全，已放弃" Red
  exit 1
}
Say "校验通过：sha256 $($got.Substring(0,16))…"

$stage = Join-Path $work "stage"
Expand-Archive -Path $zip -DestinationPath $stage -Force
if (-not (Test-Path (Join-Path $stage "app\kbpanel.py"))) {
  Say "包结构不对：$stage 下没有 app\kbpanel.py" Red
  exit 1
}

$bak = Join-Path $Root ("data\_appbak\upd-" + $newVer + "-" + (Get-Date -Format "yyyyMMdd-HHmmss"))
New-Item -ItemType Directory -Force -Path $bak | Out-Null
foreach ($n in @("app", "manual")) {
  if (Test-Path (Join-Path $Root $n)) { Copy-Item (Join-Path $Root $n) $bak -Recurse -Force }
}
foreach ($n in @("README.md", "RELEASE.md")) {
  if (Test-Path (Join-Path $Root $n)) { Copy-Item (Join-Path $Root $n) $bak -Force }
}
Say "旧版本已备份到 $bak"

Say "停面板…"
Log "开始升级 $script:curVer -> $newVer"
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*kbpanel*" } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
for ($i = 0; $i -lt 40; $i++) {
  $p = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
  if (-not $p) { break }
  Start-Sleep -Milliseconds 500
}

function Start-Panel {
  Start-Process -FilePath $PyW -ArgumentList "`"$AppPy`"" -WorkingDirectory $Root -WindowStyle Hidden
}

function Wait-Panel([int]$sec) {
  $end = (Get-Date).AddSeconds($sec)
  while ((Get-Date) -lt $end) {
    try {
      $tok = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes(
          ((Get-Content -Path (Join-Path $Root "data\admin.token") -TotalCount 1) -join "")))
      $r = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/api/me" -Headers @{ Authorization = "Basic $tok" } -TimeoutSec 4
      if ($r.ver) { return $r.ver }
    } catch { }
    Start-Sleep -Milliseconds 800
  }
  return ""
}

try {
  foreach ($n in @("app", "manual")) {
    $src = Join-Path $stage $n
    if (Test-Path $src) { Copy-Item (Join-Path $src "*") (Join-Path $Root $n) -Recurse -Force }
  }
  foreach ($n in @("README.md", "RELEASE.md")) {
    $src = Join-Path $stage $n
    if (Test-Path $src) { Copy-Item $src (Join-Path $Root $n) -Force }
  }
  Say "文件已替换，启动新版本…"
  Start-Panel
  $runVer = Wait-Panel 60
  if ($runVer -and ($runVer -eq $newVer -or $runVer -gt $script:curVer)) {
    Say ""
    Say "升级完成：$runVer   （日志 data\update.log）" Green
    Log "升级完成：$runVer"
  } else {
    throw "新版本没起来（探活读到 '$runVer'）"
  }
} catch {
  Say "升级出错：$($_.Exception.Message)，回滚…" Red
  Log "升级失败：$($_.Exception.Message)，回滚"
  Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like "*kbpanel*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
  Start-Sleep -Seconds 2
  foreach ($n in @("app", "manual")) {
    $src = Join-Path $bak $n
    if (Test-Path $src) {
      $dst = Join-Path $Root $n
      if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
      Copy-Item $src $dst -Recurse -Force
    }
  }
  foreach ($n in @("README.md", "RELEASE.md")) {
    if (Test-Path (Join-Path $bak $n)) { Copy-Item (Join-Path $bak $n) (Join-Path $Root $n) -Force }
  }
  Start-Panel
  $back = Wait-Panel 60
  Say "已回滚到 $back，请把 data\update.log 发出来看看" Yellow
  Log "已回滚：$back"
  exit 1
}
