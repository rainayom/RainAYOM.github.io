# 知识库链接采集器 · 浏览器扩展一键安装（Windows PowerShell 5.1+ / 7）
#
# 一行装（推荐）：
#   & ([scriptblock]::Create((irm 'https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/server/web/ext/install-link-collector.ps1'))) -Api 'http://192.168.7.130:8090' -User 'admin' -Pass '你的密码'
#
# 参数：
#   -Api     面板地址，默认 http://192.168.7.130:8090
#   -User    面板账号，默认 admin
#   -Pass    面板密码（留空则装完在扩展里填）
#   -Dir     安装目录，默认 $HOME\kb-link-collector
#   -Browser chrome | edge | brave（只影响最后自动打开哪个扩展页）
#   -NoOpen  不自动打开浏览器
param(
  [string]$Api = 'http://192.168.7.130:8090',
  [string]$User = 'admin',
  [string]$Pass = '',
  [string]$Dir = (Join-Path $HOME 'kb-link-collector'),
  [string]$Browser = 'chrome',
  [switch]$NoOpen
)

$ErrorActionPreference = 'Stop'
$raw = 'https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/server/web/ext/link-collector'
$files = @('manifest.json', 'popup.html', 'popup.js')

Write-Host "→ 安装目录：$Dir"
New-Item -ItemType Directory -Force -Path $Dir | Out-Null

foreach ($f in $files) {
  Write-Host "  下载 $f"
  try {
    Invoke-WebRequest -UseBasicParsing -Uri "$raw/$f" -OutFile (Join-Path $Dir $f) -TimeoutSec 30
  } catch {
    Write-Host "下载 $f 失败：$($_.Exception.Message)" -ForegroundColor Red
    exit 1
  }
}

# 面板地址/账号写进 config.json，扩展首次打开自动带上
$cfg = [ordered]@{ api = $Api; user = $User; pass = $Pass } | ConvertTo-Json -Compress
$cfgPath = Join-Path $Dir 'config.json'
[IO.File]::WriteAllText($cfgPath, $cfg, (New-Object System.Text.UTF8Encoding($false)))

# 面板连通性自检
try {
  $pair = "$User`:$Pass"
  $b64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($pair))
  $h = @{ Authorization = "Basic $b64" }
  Invoke-RestMethod -Uri "$($Api.TrimEnd('/'))/api/links/ping" -Headers $h -TimeoutSec 6 | Out-Null
  Write-Host "→ 面板连通正常：$Api" -ForegroundColor Green
} catch {
  Write-Host "! 面板暂时连不上（$Api）。扩展能装，但点采集会失败，稍后确认地址/账号。" -ForegroundColor Yellow
}

Write-Host ''
Write-Host "文件已就位：$Dir"
Write-Host ''
Write-Host '最后一步（浏览器安全机制，脚本不能代点）：'
Write-Host '  1) 打开 chrome://extensions （Edge：edge://extensions）'
Write-Host '  2) 右上角打开「开发者模式」'
Write-Host '  3) 点「加载解压缩的扩展」，选中上面的目录'
Write-Host '  4) 打开要采集的语雀/公众号文章，点工具栏「🗃 链接采集」→「加入并下载」'
Write-Host ''

Set-Clipboard -Value $Dir

if (-not $NoOpen) {
  $url = switch ($Browser) {
    'edge'  { 'edge://extensions' }
    'brave' { 'brave://extensions' }
    default { 'chrome://extensions' }
  }
  try { Start-Process $url } catch { Write-Host "（自动打开失败，手动打开 $url）" }
  Start-Process explorer.exe -ArgumentList $Dir
  Write-Host "（已打开 $url 和安装目录；目录路径已复制到剪贴板）"
}