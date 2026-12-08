#requires -Version 5.1
<#
    运维知识库 · Windows 控制台 一键安装
    在线：install-online.ps1
    离线：install-offline.ps1（等价于 install.ps1 -Offline）
#>
[CmdletBinding()]
param(
    [string]$Dir = "$env:LOCALAPPDATA\KBConsole",
    [int]$SitePort = 8000,
    [int]$AdminPort = 8090,
    [switch]$Offline,
    [switch]$EnableSmb,
    [switch]$NoSmb,
    [switch]$NoStart,
    [switch]$NoShortcut,
    [switch]$Force
)

# 原生命令（pip/mkdocs）会把 stderr 当错误，5.1 下配合 Stop 会误判，这里用 Continue + 显式检查 $LASTEXITCODE
$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$AppSrc = Join-Path $Root "app"
$Seed = Join-Path $Root "seed-docs"
$OfflineRuntime = Join-Path $Root "offline\runtime"
$OfflineWheels = Join-Path $Root "offline\wheels"
$LogFile = Join-Path $env:TEMP "kb-install.log"

function Say($m, $c = "Gray") { Write-Host $m -ForegroundColor $c }
function Step($m) { Write-Host "`n==> $m" -ForegroundColor Cyan }

function New-Shortcut {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Target,
        [Alias("Args", "Arguments")][string]$ArgLine = "",
        [string]$WorkDir = "",
        [string]$Icon = "",
        [string]$Desc = "运维知识库控制台"
    )
    $sh = New-Object -ComObject WScript.Shell
    $sc = $sh.CreateShortcut($Path)
    $sc.TargetPath = $Target
    $sc.Arguments = $ArgLine
    $sc.WorkingDirectory = $WorkDir
    if ($Icon) { $sc.IconLocation = $Icon }
    $sc.Description = $Desc
    $sc.Save()
}

Say "运维知识库 · Windows 控制台 安装程序" "White"
Say "安装目录：$Dir"

# ---------------------------------------------------------------- 0. 预检
Step "检查环境"
if (-not (Test-Path $AppSrc)) { throw "找不到 app 目录，请把整个安装包解压后再运行" }
if ($Dir -match '[\u4e00-\u9fa5]') {
    Say "提示：安装路径含中文可能影响个别组件，建议用 $env:LOCALAPPDATA\KBConsole" "Yellow"
}
New-Item -ItemType Directory -Force -Path $Dir | Out-Null
$AppDir = Join-Path $Dir "app"
$DataDir = Join-Path $Dir "data"
$DocsDir = Join-Path $Dir "docs"
$SiteDir = Join-Path $Dir "site"
New-Item -ItemType Directory -Force -Path $AppDir, $DataDir, $DocsDir, $SiteDir | Out-Null
foreach ($f in @("README.md", "RELEASE.md")) {
    if (Test-Path (Join-Path $Root $f)) { Copy-Item (Join-Path $Root $f) $Dir -Force }
}
if (Test-Path (Join-Path $Root "manual")) {
    Copy-Item (Join-Path $Root "manual") $Dir -Recurse -Force
}

# 已在运行则先停掉（覆盖升级）
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe' OR Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -like "*$AppDir*kbpanel.py*" } |
    ForEach-Object { Say "停止正在运行的实例 PID $($_.ProcessId)" "DarkYellow"; Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Milliseconds 600

# ---------------------------------------------------------------- 1. 运行时
Step "准备 Python 运行时"
$Py = $null
$PyW = $null

if ($Offline) {
    if (-not (Test-Path (Join-Path $OfflineRuntime "python.exe"))) {
        throw "离线包缺少 offline\runtime，请用 tools\build-offline.ps1 生成，或改用 install-online.ps1"
    }
    if (Test-Path (Join-Path $Dir "runtime")) { Remove-Item (Join-Path $Dir "runtime") -Recurse -Force }
    Copy-Item $OfflineRuntime (Join-Path $Dir "runtime") -Recurse -Force
    $Py = Join-Path $Dir "runtime\python.exe"
    $PyW = Join-Path $Dir "runtime\pythonw.exe"
    Say "使用离线运行时：$Py"
} else {
    function Invoke-Py {
        param([string[]]$Cmd, [string[]]$Rest)
        $exe = $Cmd[0]
        $pre = @()
        if ($Cmd.Count -gt 1) { $pre = $Cmd[1..($Cmd.Count - 1)] }
        & $exe @pre @Rest
    }

    $pyCmd = $null
    foreach ($name in @("py", "python")) {
        if (-not (Get-Command $name -ErrorAction SilentlyContinue)) { continue }
        $try = if ($name -eq "py") { @("py", "-3") } else { @("python") }
        try {
            $v = Invoke-Py $try @("-c", "import sys;print('%d.%d'%sys.version_info[:2])") 2>$null
            if ($LASTEXITCODE -eq 0 -and $v -and [version]$v -ge [version]"3.9") { $pyCmd = $try; break }
        } catch { }
    }
    if (-not $pyCmd) {
        Say "未找到 Python 3.9+，尝试用 winget 安装 3.12…" "Yellow"
        if (Get-Command winget -ErrorAction SilentlyContinue) {
            winget install -e --id Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements | Out-Host
            $pyPath = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
            if (Test-Path $pyPath) { $pyCmd = @($pyPath) }
        }
        if (-not $pyCmd) { throw "没有可用的 Python。请先安装 Python 3.9+（勾选 Add to PATH），或改用离线包。" }
    }
    Say "使用 Python：$($pyCmd -join ' ')"

    $Venv = Join-Path $Dir "runtime"
    if (-not (Test-Path (Join-Path $Venv "Scripts\python.exe"))) {
        Say "创建虚拟环境…"
        Invoke-Py $pyCmd @("-m", "venv", $Venv)
        if ($LASTEXITCODE -ne 0) { throw "创建虚拟环境失败" }
    }
    $Py = Join-Path $Venv "Scripts\python.exe"
    $PyW = Join-Path $Venv "Scripts\pythonw.exe"

    Step "安装依赖（pystray / Pillow / MkDocs Material）"
    $req = Join-Path $AppSrc "requirements.txt"
    & $Py -m pip install --disable-pip-version-check --upgrade pip 2>&1 | Out-Host
    & $Py -m pip install --disable-pip-version-check -r $req 2>&1 | Out-Host
    if ($LASTEXITCODE -ne 0) {
        Say "默认源失败，换清华镜像重试…" "Yellow"
        & $Py -m pip install --disable-pip-version-check -r $req -i https://pypi.tuna.tsinghua.edu.cn/simple 2>&1 | Out-Host
        if ($LASTEXITCODE -ne 0) { throw "依赖安装失败，检查网络或改用离线包" }
    }
}

& $Py -c "import sys;print('Python', sys.version.split()[0])"
if ($LASTEXITCODE -ne 0) { throw "运行时不可用：$Py" }

# ---------------------------------------------------------------- 2. 文件
Step "部署程序文件"
Copy-Item (Join-Path $AppSrc "kbpanel.py") $AppDir -Force
Copy-Item (Join-Path $AppSrc "panel.html") $AppDir -Force
# 快捷方式图标（现代扁平风，随 app 目录一起装）
if (Test-Path (Join-Path $AppSrc "icons")) {
    New-Item -ItemType Directory -Force -Path (Join-Path $AppDir "icons") | Out-Null
    Copy-Item (Join-Path $AppSrc "icons\*.ico") (Join-Path $AppDir "icons") -Force
}
if (Test-Path (Join-Path $AppSrc "vendor")) {
    Copy-Item (Join-Path $AppSrc "vendor") $AppDir -Recurse -Force
}
if (Test-Path (Join-Path $AppSrc "requirements.txt")) { Copy-Item (Join-Path $AppSrc "requirements.txt") $AppDir -Force }

# 共享连接向导（双击即用，安装目录与包根各一份）
$ClientHta = Join-Path $Root "连接知识库共享.hta"
if (Test-Path $ClientHta) { Copy-Item $ClientHta $Dir -Force }

$DocsCount = (Get-ChildItem $DocsDir -Recurse -Filter *.md -ErrorAction SilentlyContinue | Measure-Object).Count
$SeedDocs = Join-Path $Seed "docs"
if ($DocsCount -eq 0 -and (Test-Path $SeedDocs)) {
    Say "写入知识库内容（与线上 1.3 版一致）"
    Copy-Item (Join-Path $SeedDocs "*") $DocsDir -Recurse -Force
    Say ("  已放入 {0} 个文件" -f (Get-ChildItem $DocsDir -Recurse -File | Measure-Object).Count)
} elseif ($DocsCount -gt 0) {
    Say "docs 已有内容，保留不动（升级不覆盖）"
}

foreach ($sub in @("overrides", "hooks")) {
    $srcSub = Join-Path $Seed $sub
    if ((Test-Path $srcSub) -and -not (Test-Path (Join-Path $Dir $sub))) {
        Copy-Item $srcSub (Join-Path $Dir $sub) -Recurse -Force
    }
}

$MkdocsYml = Join-Path $Seed "mkdocs.yml"
if ((Test-Path $MkdocsYml) -and -not (Test-Path (Join-Path $Dir "mkdocs.yml"))) {
    Copy-Item $MkdocsYml (Join-Path $Dir "mkdocs.yml")
    Say "写入 mkdocs.yml（主题、导航、插件与线上一致）"
}

# 配置文件：已存在则合并端口，不覆盖自定义指标等
$CfgPath = Join-Path $DataDir "config.json"
$Cfg = @{}
if (Test-Path $CfgPath) {
    try { (Get-Content $CfgPath -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $Cfg[$_.Name] = $_.Value } } catch { }
}
$Cfg["site_port"] = $SitePort
$Cfg["admin_port"] = $AdminPort
if (-not $Cfg.ContainsKey("range")) { $Cfg["range"] = 21600 }
if (-not $Cfg.ContainsKey("custom")) { $Cfg["custom"] = @() }
if (-not $Cfg.ContainsKey("smb_name")) { $Cfg["smb_name"] = "KB" }
($Cfg | ConvertTo-Json -Depth 6) | Set-Content -Encoding UTF8 $CfgPath
Say "配置：$CfgPath"

# ---------------------------------------------------------------- 3. 站点
Step "生成知识库站点"
$SiteIndex = Join-Path $SiteDir "index.html"
if (-not (Test-Path $SiteIndex)) {
    Push-Location $Dir
    try {
        & $Py -m mkdocs build --clean 2>&1 | Out-Host
        if ($LASTEXITCODE -ne 0) {
            Say "MkDocs 构建失败（缺 mkdocs.yml 时正常），先放一个占位页" "Yellow"
            @"
<!DOCTYPE html><meta charset="utf-8"><title>运维知识库</title>
<body style="font-family:system-ui;background:#0f1319;color:#e6ecf5;padding:40px">
<h1>知识库还没构建</h1>
<p>把 MkDocs 仓库的 docs/、mkdocs.yml 放进 $Dir，然后在面板点「重建站点」。</p>
<p>现在可以先打开管理面板编辑 Markdown。</p>
"@ | Set-Content -Encoding UTF8 $SiteIndex
        }
    } finally { Pop-Location }
} else { Say "站点已存在，跳过构建" }

# ---------------------------------------------------------------- 4. 快捷方式
function Set-RunAsAdmin([string]$LnkPath) {
    try {
        $key = "HKCU:\Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers"
        if (-not (Test-Path $key)) { New-Item -Path $key -Force | Out-Null }
        $cur = (Get-ItemProperty -Path $key -Name $LnkPath -ErrorAction SilentlyContinue).$LnkPath
        $val = "~ RUNASADMIN"
        if ($cur -and $cur -notmatch "RUNASADMIN") { $val = "$cur RUNASADMIN" }
        New-ItemProperty -Path $key -Name $LnkPath -Value $val -PropertyType String -Force | Out-Null
        return $true
    } catch {
        return $false
    }
}
Step "创建快捷方式"
$StartMenu = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"
$Lnk = Join-Path $StartMenu "运维知识库控制台.lnk"
$IconTarget = if (Test-Path $PyW) { $PyW } else { $Py }
# 快捷方式用自带的现代图标，取不到时回退到 pythonw / mshta 的系统图标
$KbIcon = Join-Path $AppDir "icons\kb.ico"
if (-not (Test-Path $KbIcon)) { $KbIcon = $IconTarget }
$ShareIcon = Join-Path $AppDir "icons\share.ico"
if (-not (Test-Path $ShareIcon)) { $ShareIcon = (Join-Path $env:SystemRoot "System32\mshta.exe") }
if (-not $NoShortcut) {
    New-Shortcut -Path $Lnk -Target $IconTarget -ArgLine "`"$AppDir\kbpanel.py`"" -WorkDir $Dir -Icon $KbIcon
    Say "开始菜单：$Lnk"

    $Desktop = [Environment]::GetFolderPath("Desktop")
    $DeskLnk = ""
    if ($Desktop) {
        $DeskLnk = Join-Path $Desktop "运维知识库.lnk"
        New-Shortcut -Path $DeskLnk -Target $IconTarget -ArgLine "`"$AppDir\kbpanel.py`"" -WorkDir $Dir -Icon $KbIcon
        Say "桌面快捷方式已创建"
    }
    $InnerLnk = Join-Path $Dir "运维知识库控制台.lnk"
    New-Shortcut -Path $InnerLnk -Target $IconTarget -ArgLine "`"$AppDir\kbpanel.py`"" -WorkDir $Dir -Icon $KbIcon

    # 三个入口都设为「以管理员身份运行」：SMB 建共享/改防火墙必须要管理员
    $n = 0
    foreach ($p in @($Lnk, $DeskLnk, $InnerLnk)) {
        if ($p -and (Test-Path $p) -and (Set-RunAsAdmin $p)) { $n++ }
    }
    Say "已设置管理员运行：$n 个快捷方式（双击会弹 UAC）"
} else {
    Say "已跳过快捷方式（-NoShortcut）"
}

# ---------------------------------------------------------------- 5. SMB
$Ip = ""
try {
    $Ip = (Get-NetIPConfiguration -ErrorAction Stop |
        Where-Object { $_.IPv4DefaultGateway -ne $null -and $_.NetAdapter.Status -eq "Up" } |
        Select-Object -First 1).IPv4Address.IPAddress
} catch { }
if (-not $Ip) {
    try {
        $Ip = (Get-NetIPAddress -AddressFamily IPv4 -ErrorAction Stop |
            Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254*" -and
                $_.InterfaceAlias -notmatch "VMware|vEthernet|Loopback|VirtualBox|Hyper-V|WSL" } |
            Select-Object -First 1).IPAddress
    } catch { }
}
if (-not $Ip) { $Ip = "$env:COMPUTERNAME" }

$SmbName = "KB"
$SmbUser = "KBUser"
$SmbPass = ""
$SmbOk = $false
$SmbNote = ""
$SmbJson = Join-Path $DataDir "smb.json"
$DoSmb = -not $NoSmb

if ($DoSmb) {
    Step "配置 SMB 共享（局域网直接编辑文档）"
    $isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    if (-not $isAdmin) {
        $SmbNote = "需要管理员权限"
        Say "当前不是管理员，暂时建不了共享。装完后用管理员运行一次，或在面板「设置」里点「创建 / 修复共享」。" "Yellow"
    } else {
        # 复用已有共享账号密码，升级不打断别人的连接
        if (Test-Path $SmbJson) {
            try { $SmbPass = (Get-Content $SmbJson -Raw -Encoding UTF8 | ConvertFrom-Json).pass } catch { }
        }
        if (-not $SmbPass) {
            $chars = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
            $rnd = New-Object System.Random
            $SmbPass = -join (1..14 | ForEach-Object { $chars[$rnd.Next($chars.Length)] })
        }
        try {
            Set-Service -Name LanmanServer -StartupType Automatic -ErrorAction SilentlyContinue
            Start-Service -Name LanmanServer -ErrorAction SilentlyContinue

            $sh = Get-SmbShare -Name $SmbName -ErrorAction SilentlyContinue
            if ($sh) {
                if ($sh.Path -ne $DocsDir) {
                    Say "共享 $SmbName 原来指向 $($sh.Path)，与当前目录不一致，按新目录重建" "Yellow"
                    Remove-SmbShare -Name $SmbName -Force
                    $sh = $null
                } else {
                    Say "共享 $SmbName 已存在（$DocsDir），沿用"
                }
            }
            if (-not $sh) {
                New-SmbShare -Name $SmbName -Path $DocsDir -FullAccess "Everyone" | Out-Null
            }

            $sec = ConvertTo-SecureString $SmbPass -AsPlainText -Force
            $acc = "$env:COMPUTERNAME\$SmbUser"
            if (-not (Get-LocalUser -Name $SmbUser -ErrorAction SilentlyContinue)) {
                New-LocalUser -Name $SmbUser -Password $sec -FullName "知识库共享账号" `
                    -Description "运维知识库 SMB 共享专用账号" -PasswordNeverExpires -UserMayNotChangePassword | Out-Null
                Add-LocalGroupMember -Group "Users" -Member $SmbUser -ErrorAction SilentlyContinue
                Say "已创建共享账号：$SmbUser"
            } else {
                Set-LocalUser -Name $SmbUser -Password $sec -PasswordNeverExpires $true -ErrorAction SilentlyContinue
                Enable-LocalUser -Name $SmbUser -ErrorAction SilentlyContinue
                Say "共享账号已存在，密码已同步"
            }

            Grant-SmbShareAccess -Name $SmbName -AccountName $acc -AccessRight Full -Force -ErrorAction SilentlyContinue | Out-Null
            & "$env:SystemRoot\System32\icacls.exe" $DocsDir /grant "${acc}:(OI)(CI)M" /T /C /Q 2>&1 | Out-Null

            if (-not (Get-NetFirewallRule -DisplayName "KB Console SMB" -ErrorAction SilentlyContinue)) {
                New-NetFirewallRule -DisplayName "KB Console SMB" -Direction Inbound -Protocol TCP `
                    -LocalPort 445 -Action Allow -Profile Domain,Private | Out-Null
            }

            $SmbOk = $true
            Say "共享：\\$Ip\$SmbName  ->  $DocsDir"
            Say "账号：$SmbUser / $SmbPass" "Yellow"
        } catch {
            $SmbNote = "$_"
            Say "创建共享失败：$_" "Yellow"
        }
        @{ name = $SmbName; path = $DocsDir; user = $SmbUser; pass = $SmbPass; host = $Ip; ok = $SmbOk; at = (Get-Date -Format "s") } |
            ConvertTo-Json | Set-Content -Encoding UTF8 $SmbJson
    }
} else {
    Say "已按 -NoSmb 跳过共享（可稍后在面板「设置」里开启）"
}

# ---------------------------------------------------------------- 5b. 共享入口（桌面 + 此电脑网络位置）
Step "创建共享入口"
$Mshta = Join-Path $env:SystemRoot "System32\mshta.exe"
$ClientPath = Join-Path $Dir "连接知识库共享.hta"
# 兜底再拷一次：上面的拷贝可能因为源在包根而漏掉
if (-not (Test-Path $ClientPath)) {
    $srcHta = Join-Path $Root "连接知识库共享.hta"
    if (Test-Path $srcHta) {
        Copy-Item $srcHta $Dir -Force
        Say "连接知识库共享.hta 已放入安装目录"
    }
}
if ($NoShortcut) {
    Say "已跳过快捷方式（-NoShortcut）"
} else {
    if (Test-Path $ClientPath) {
        $Desktop = [Environment]::GetFolderPath("Desktop")
        if ($Desktop) {
            New-Shortcut (Join-Path $Desktop "运维知识库（共享编辑）.lnk") $Mshta "`"$ClientPath`"" $Dir $ShareIcon "连接知识库共享，用编辑器直接改文档"
            Say "桌面：运维知识库（共享编辑）"
        }
    } else {
        Say "未找到 连接知识库共享.hta，跳过共享编辑入口" "Yellow"
    }
    if ($DoSmb -and $SmbOk) {
        try {
            $NetDir = Join-Path $env:APPDATA "Microsoft\Windows\Network Shortcuts"
            New-Item -ItemType Directory -Force -Path $NetDir | Out-Null
            $NetLnk = Join-Path $NetDir "运维知识库 ($Ip).lnk"
            New-Shortcut $NetLnk "\\$Ip\$SmbName" "" "" "" "运维知识库文档共享"
            Say "网络位置：此电脑 →「运维知识库 ($Ip)」"
        } catch { Say "写网络位置失败：$_" "Yellow" }
    }
}

# ---------------------------------------------------------------- 6. 启动
if (-not $NoStart) {
    Step "启动控制台"
    Start-Process -FilePath $IconTarget -ArgumentList "`"$AppDir\kbpanel.py`"" -WorkingDirectory $Dir
    Start-Sleep -Seconds 3
}

$token = ""
$TokenPath = Join-Path $DataDir "admin.token"
if (Test-Path $TokenPath) { $token = (Get-Content $TokenPath -Raw -Encoding UTF8).Trim() }
if (-not $token) {
    $chars = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    $rnd = New-Object System.Random
    $gen = -join (1..16 | ForEach-Object { $chars[$rnd.Next($chars.Length)] })
    $token = "admin:$gen"
    New-Item -ItemType Directory -Path $DataDir -Force | Out-Null
    Set-Content -Path $TokenPath -Value $token -Encoding UTF8 -NoNewline
    Write-Host "  已生成管理员密码（见 安装信息.txt）" -ForegroundColor Gray
}

# ---------------------------------------------------------------- 7. 安装信息
$User = "admin"; $Pw = $token
if ($token -match "^([^:]*):(.*)$") { $User = $Matches[1]; $Pw = $Matches[2] }
# IP 已在 SMB 段算出（$Ip）

$InfoLines = @(
    "运维知识库控制台 — 安装信息",
    "安装时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')",
    "安装目录：$Dir",
    "",
    "【访问地址】",
    "知识库站点（本机）    http://127.0.0.1:$SitePort/",
    "知识库站点（局域网）  http://${Ip}:$SitePort/",
    "管理面板（本机）      http://127.0.0.1:$AdminPort/",
    "管理面板（局域网）    http://${Ip}:$AdminPort/",
    "账号：$User",
    "密码：$Pw",
    "密码文件：$TokenPath",
    "",
    "【SMB 共享（局域网直接编辑文档）】",
    $(if ($SmbOk) { "SMB 共享：\\$Ip\$SmbName" } else { "SMB 共享：（未创建，$SmbNote；以管理员运行 install.bat 选 3 或在面板「设置」点「创建 / 修复共享」）" }),
    "SMB 账号：$SmbUser",
    "SMB 密码：$SmbPass",
    "连接向导：双击本目录「连接知识库共享.hta」",
    "其他电脑：把「连接知识库共享.hta」拷过去双击，选「其他服务器」填 $Ip 与上面的账号密码",
    "本机直接打开：\\$Ip\$SmbName（也可在「此电脑」下方网络位置里点「运维知识库 ($Ip)」）",
    "",
    "【常用操作】",
    "启动 / 打开面板：桌面「运维知识库」快捷方式，或任务栏右下角托盘右键",
    "重建站点：托盘右键 → 重建站点",
    "卸载：install.bat 选 5，或直接运行 uninstall.ps1",
    "日志：$(Join-Path $DataDir 'panel.log')",
    "手册：$(Join-Path $Dir 'manual\01-安装.md')",
    "",
    "【目录】",
    "docs\ 文档    site\ 构建产物    data\ 配置与历史    runtime\ Python 运行时",
    "",
    "本文件由程序自动生成，端口或密码变化后会自动同步更新。"
)
$InfoPath = Join-Path $Dir "安装信息.txt"
Set-Content -Path $InfoPath -Value ($InfoLines -join "`r`n") -Encoding UTF8

Write-Host ""
Write-Host "安装完成" -ForegroundColor Green
Write-Host "  知识库站点  http://127.0.0.1:$SitePort/" -ForegroundColor White
Write-Host "  管理面板    http://127.0.0.1:$AdminPort/" -ForegroundColor White
if ($token) { Write-Host "  账号        $User / $Pw" -ForegroundColor Yellow }
if ($SmbOk) {
    Write-Host "  SMB 共享    \\$Ip\$SmbName   账号 $SmbUser / $SmbPass" -ForegroundColor Yellow
    Write-Host "  连接向导    桌面「运维知识库（共享编辑）」，或本目录 连接知识库共享.hta" -ForegroundColor Gray
}
Write-Host "  安装信息    $InfoPath（面板「访问入口」可下载）" -ForegroundColor Gray
Write-Host "  托盘图标在任务栏右下角，右键可打开页面 / 重建 / 共享 / 开机自启" -ForegroundColor Gray
Write-Host "  卸载：运行 uninstall.ps1" -ForegroundColor Gray
