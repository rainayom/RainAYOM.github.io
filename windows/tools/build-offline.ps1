#requires -Version 5.1
<#
    生成离线运行时：把嵌入式 Python 解到 offline\runtime，并把 offline\wheels 里的
    .whl 直接解包进 site-packages（不需要 pip、不需要联网）。
    用法：.\tools\build-offline.ps1
#>
param(
    [string]$PythonZip = "",
    [switch]$Force
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Offline = Join-Path $Root "offline"
$Runtime = Join-Path $Offline "runtime"
$Wheels = Join-Path $Offline "wheels"
if (-not $PythonZip) { $PythonZip = Join-Path $Offline "python-embed.zip" }

function Say($m, $c = "Gray") { Write-Host $m -ForegroundColor $c }

if (-not (Test-Path $PythonZip)) {
    Say "缺少 $PythonZip" "Red"
    Say "从 https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip 下载后放到 offline\python-embed.zip" "Yellow"
    exit 1
}
if ((Test-Path $Runtime) -and $Force) { Remove-Item $Runtime -Recurse -Force }
if (-not (Test-Path $Runtime)) {
    New-Item -ItemType Directory -Force -Path $Runtime | Out-Null
    Expand-Archive -Path $PythonZip -DestinationPath $Runtime -Force
}

# 1. 打开 site-packages
$pth = Get-ChildItem $Runtime -Filter "python*._pth" | Select-Object -First 1
if ($pth) {
    $lines = Get-Content $pth.FullName
    $lines = $lines | ForEach-Object { if ($_ -eq "#import site") { "import site" } else { $_ } }
    if (-not ($lines -match "Lib/site-packages")) { $lines += "Lib/site-packages" }
    if (-not ($lines -match "^import site$")) { $lines += "import site" }
    Set-Content -Path $pth.FullName -Value $lines -Encoding ASCII
    Say "已启用 import site：$($pth.Name)"
}

# 2. 解 wheel
$SitePackages = Join-Path $Runtime "Lib\site-packages"
New-Item -ItemType Directory -Force -Path $SitePackages | Out-Null
$whl = Get-ChildItem $Wheels -Filter *.whl -ErrorAction SilentlyContinue
if (-not $whl) { Say "offline\wheels 里没有 .whl" "Yellow" }
foreach ($w in $whl) {
    $tmp = Join-Path $env:TEMP ("kbwhl_" + [guid]::NewGuid().ToString("N").Substring(0, 8))
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    Copy-Item $w.FullName (Join-Path $tmp "pkg.zip")
    Expand-Archive -Path (Join-Path $tmp "pkg.zip") -DestinationPath $SitePackages -Force
    Remove-Item $tmp -Recurse -Force
    Say "  + $($w.Name)"
}

# 3. 验证
$py = Join-Path $Runtime "python.exe"
& $py -c "import pystray, PIL, mkdocs, material; print('runtime ok, mkdocs', mkdocs.__version__)"
if ($LASTEXITCODE -ne 0) { Say "运行时自检失败" "Red"; exit 1 }

$size = "{0:N1} MB" -f ((Get-ChildItem $Runtime -Recurse -File | Measure-Object Length -Sum).Sum / 1MB)
Say "离线运行时就绪：$Runtime（$size）" "Green"