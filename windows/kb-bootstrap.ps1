#requires -Version 5.1
<#
    运维知识库 · Windows 一键引导（安装 + 更新）

    一条命令搞定：
      1. 先测 GitHub 连通性（github.com / raw / api），不通就找本机 steamcommunity_302 并拉起加速，再测
      2. 看本机是否已有知识库在跑（kbpanel.py 进程、8000/8090 端口）
      3. 没装就按 GitHub 上的安装包自动装；装了就走 一键更新.ps1 升到最新
      4. 全程进度 + 进度条，结束输出地址、账号、密码、更新结果，并把结果存成 JSON

    用法（CMD / PowerShell 都行）：
      powershell -NoProfile -ExecutionPolicy Bypass -Command "iwr -UseBasicParsing 'https://raw.githubusercontent.com/rainayom/RainAYOM.github.io/main/windows/kb-bootstrap.ps1' -OutFile $env:TEMP\kb-bootstrap.ps1; & $env:TEMP\kb-bootstrap.ps1"

    参数：
      -Dir D:\KBConsole   指定安装目录（默认按已装目录，没有就 %LOCALAPPDATA%\KBConsole）
      -CheckOnly          只体检：连通性、进程、目录、版本，不动任何文件
      -NoUpdate           只安装/只体检，不升级
      -Skip302            跳过 302 处理（网络本来通的时候无所谓）
      -SitePort / -AdminPort  首次安装时的端口
      -Token ghp_xxx      私有仓库才需要

    结果文件：
      <安装目录>\data\bootstrap-<时间>.json
      %ProgramData%\KBConsole\bootstrap-last.json
      日志：%TEMP%\kb-bootstrap.log
#>
[CmdletBinding()]
param(
    [string]$Repo = "rainayom/RainAYOM.github.io",
    [string]$Branch = "main",
    [string]$Dir = "",
    [string]$Token = "",
    [int]$SitePort = 8000,
    [int]$AdminPort = 8090,
    [switch]$NoUpdate,
    [switch]$Skip302,
    [switch]$CheckOnly,
    [switch]$Force
)

$ErrorActionPreference = "Stop"
try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch { }

$script:Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$script:LogFile = Join-Path $env:TEMP "kb-bootstrap.log"
$script:UA = "kb-bootstrap/1.0"
$script:TotalSteps = 8
$script:CurStep = 0
$script:Result = [ordered]@{
    at      = (Get-Date -Format "yyyy-MM-dd HH:mm:ss")
    host    = $env:COMPUTERNAME
    repo    = $Repo
    branch  = $Branch
    net     = @{}
    g302    = @{}
    process = @{}
    dir     = ""
    action  = ""
    install = @{}
    update  = @{}
    access  = @{}
    status  = "unknown"
    error   = ""
}

# ---------------------------------------------------------------- 输出
function Write-Log($m) {
    try {
        $line = "{0} {1}" -f (Get-Date -Format "HH:mm:ss"), $m
        Add-Content -LiteralPath $script:LogFile -Value $line -Encoding UTF8
    } catch { }
}
function Say($m, $c = "Gray") { Write-Host $m -ForegroundColor $c; Write-Log $m }
function Step($m) {
    $script:CurStep++
    $pct = [int](($script:CurStep - 1) / $script:TotalSteps * 100)
    Write-Progress -Id 1 -Activity "运维知识库 · 一键安装/更新" -Status ("[{0}/{1}] {2}" -f $script:CurStep, $script:TotalSteps, $m) -PercentComplete $pct
    Write-Host ""
    Write-Host ("[{0}/{1}] {2}" -f $script:CurStep, $script:TotalSteps, $m) -ForegroundColor Cyan
    Write-Log ("STEP {0}/{1} {2}" -f $script:CurStep, $script:TotalSteps, $m)
    $script:Result.steps += ("[{0}/{1}] {2}" -f $script:CurStep, $script:TotalSteps, $m)
}
function Done-Progress {
    Write-Progress -Id 1 -Activity "运维知识库 · 一键安装/更新" -Completed
}
function Bar($label, $cur, $total) {
    $w = 28
    $pct = 0
    if ($total -gt 0) { $pct = [math]::Min(100, [int]($cur * 100 / $total)) }
    $fill = [int]($pct * $w / 100)
    $bar = ("#" * $fill) + ("-" * ($w - $fill))
    $mb = "{0:N1}/{1:N1} MB" -f ($cur / 1MB), ($total / 1MB)
    if ($total -le 0) { $mb = "{0:N1} MB" -f ($cur / 1MB) }
    Write-Host ("`r  {0} [{1}] {2,3}%  {3}   " -f $label, $bar, $pct, $mb) -NoNewline
    Write-Progress -Id 2 -Activity $label -Status $mb -PercentComplete $pct
}

# ---------------------------------------------------------------- 网络
function Test-Url($url, $ms = 6000, $useGet = $false) {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    try {
        $req = [Net.HttpWebRequest]::Create($url)
        $req.Method = if ($useGet) { "GET" } else { "HEAD" }
        $req.Timeout = $ms
        $req.ReadWriteTimeout = $ms
        $req.UserAgent = $script:UA
        $req.AllowAutoRedirect = $true
        $resp = $req.GetResponse()
        $code = [int]$resp.StatusCode
        if ($useGet) {
            $st = $resp.GetResponseStream()
            $buf = New-Object byte[] 4096
            [void]$st.Read($buf, 0, $buf.Length)
            $st.Close()
        }
        $resp.Close()
        $sw.Stop()
        return @{ ok = ($code -ge 200 -and $code -lt 500); ms = [int]$sw.ElapsedMilliseconds; code = $code; err = "" }
    } catch {
        $sw.Stop()
        return @{ ok = $false; ms = [int]$sw.ElapsedMilliseconds; code = 0; err = $_.Exception.Message }
    }
}

function Get-NetStatus() {
    $targets = @(
        @{ k = "github";   url = "https://github.com/$Repo"; get = $false },
        @{ k = "raw";      url = "https://raw.githubusercontent.com/$Repo/$Branch/windows/VERSION"; get = $false },
        @{ k = "api";      url = "https://api.github.com/rate_limit"; get = $true },
        @{ k = "jsdelivr"; url = "https://cdn.jsdelivr.net/gh/$Repo@$Branch/windows/VERSION"; get = $false }
    )
    $ok = 0; $out = @{}
    foreach ($t in $targets) {
        $r = Test-Url $t.url 6000 $t.get
        $out[$t.k] = $r
        $flag = if ($r.ok) { "通" } else { "不通" }
        $col = if ($r.ok) { "Green" } else { "DarkYellow" }
        Say ("  {0,-9} {1,-16} {2}" -f $t.k, $flag, ("{0}ms {1}" -f $r.ms, $r.err)) $col
        if ($r.ok) { $ok++ }
    }
    return @{ ok = ($ok -gt 0); count = $ok; detail = $out }
}

function Get-Raw($path) {
    $urls = @(
        "https://api.github.com/repos/$Repo/contents/$path`?ref=$Branch",
        "https://raw.githubusercontent.com/$Repo/$Branch/$path",
        "https://cdn.jsdelivr.net/gh/$Repo@$Branch/$path"
    )
    $last = ""
    foreach ($u in $urls) {
        try {
            $hdr = @{ "User-Agent" = $script:UA; "Accept" = "application/vnd.github.raw" }
            if ($Token) { $hdr["Authorization"] = "Bearer $Token" }
            $r = Invoke-WebRequest -Uri $u -Headers $hdr -UseBasicParsing -TimeoutSec 40
            if ($r.StatusCode -ge 200 -and $r.StatusCode -lt 300) {
                if ($r.Content -is [byte[]]) { return $r.Content }
                return [Text.Encoding]::UTF8.GetBytes([string]$r.Content)
            }
        } catch { $last = $_.Exception.Message }
    }
    throw "拉不到 $path（试了 api / raw / jsDelivr）：$last"
}

function Save-Remote($path, $outFile, $label) {
    $urls = @(
        "https://api.github.com/repos/$Repo/contents/$path`?ref=$Branch",
        "https://raw.githubusercontent.com/$Repo/$Branch/$path",
        "https://cdn.jsdelivr.net/gh/$Repo@$Branch/$path"
    )
    foreach ($u in $urls) {
        try {
            $req = [Net.HttpWebRequest]::Create($u)
            $req.UserAgent = $script:UA
            $req.Accept = "application/vnd.github.raw"
            if ($Token) { $req.Headers.Add("Authorization", "Bearer $Token") }
            $req.Timeout = 30000
            $resp = $req.GetResponse()
            $total = $resp.ContentLength
            $in = $resp.GetResponseStream()
            $fs = [IO.File]::Create($outFile)
            $buf = New-Object byte[] 131072
            $got = 0
            while (($n = $in.Read($buf, 0, $buf.Length)) -gt 0) {
                $fs.Write($buf, 0, $n); $got += $n
                Bar $label $got $total
            }
            $fs.Close(); $in.Close(); $resp.Close()
            Write-Progress -Id 2 -Activity $label -Completed
            Write-Host ""
            if ($total -gt 0 -and $got -ne $total) { throw "只下到 $got / $total 字节" }
            return $got
        } catch {
            Write-Progress -Id 2 -Activity $label -Completed
            Write-Host ""
            Write-Log ("下载失败 {0}: {1}" -f $u, $_.Exception.Message)
        }
    }
    throw "下载 $path 失败（api / raw / jsDelivr 都不行）"
}

# ---------------------------------------------------------------- 302
function Find-302Exe {
    $cands = @()
    foreach ($p in @(
            "C:\Program Files\steamcommunity_302\steamcommunity_302.exe",
            "C:\Program Files (x86)\steamcommunity_302\steamcommunity_302.exe",
            "C:\steamcommunity_302\steamcommunity_302.exe",
            "D:\steamcommunity_302\steamcommunity_302.exe",
            "E:\steamcommunity_302\steamcommunity_302.exe",
            (Join-Path $env:LOCALAPPDATA "steamcommunity_302\steamcommunity_302.exe"),
            (Join-Path $env:LOCALAPPDATA "Programs\steamcommunity_302\steamcommunity_302.exe"),
            (Join-Path $env:APPDATA "steamcommunity_302\steamcommunity_302.exe"))) {
        if (Test-Path -LiteralPath $p) { $cands += $p }
    }
    # 注册表卸载项
    foreach ($k in @("HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*",
                     "HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*",
                     "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*")) {
        try {
            Get-ItemProperty $k -ErrorAction SilentlyContinue |
                Where-Object { $_.DisplayName -match '302' -or $_.DisplayName -match 'steamcommunity' } |
                ForEach-Object {
                    if ($_.InstallLocation) {
                        $exe = Join-Path $_.InstallLocation "steamcommunity_302.exe"
                        if (Test-Path -LiteralPath $exe) { $cands += $exe }
                    }
                }
        } catch { }
    }
    # 开始菜单快捷方式
    foreach ($d in @((Join-Path $env:ProgramData "Microsoft\Windows\Start Menu\Programs"),
                     (Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs"))) {
        try {
            Get-ChildItem -LiteralPath $d -Recurse -Filter "*302*.lnk" -ErrorAction SilentlyContinue | ForEach-Object {
                $sh = New-Object -ComObject WScript.Shell
                $t = $sh.CreateShortcut($_.FullName).TargetPath
                if ($t -and (Test-Path -LiteralPath $t)) { $cands += $t }
            }
        } catch { }
    }
    $cands = $cands | Select-Object -Unique
    if ($cands.Count -gt 0) { return $cands[0] }
    return ""
}

function Get-302State {
    $procs = @(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '302' })
    $hostsFile = Join-Path $env:SystemRoot "System32\drivers\etc\hosts"
    $hostsOk = $false
    try {
        $hostsOk = [bool](Select-String -LiteralPath $hostsFile -Pattern 'S302 BEGIN' -Quiet -ErrorAction SilentlyContinue)
        if (-not $hostsOk) {
            $hostsOk = [bool](Select-String -LiteralPath $hostsFile -Pattern 'github\.com' -Quiet -ErrorAction SilentlyContinue)
        }
    } catch { }
    return @{
        running = ($procs.Count -gt 0)
        procs   = (@($procs | ForEach-Object { $_.ProcessName }) | Select-Object -Unique)
        hosts   = $hostsOk
        exe     = (Find-302Exe)
    }
}

function Start-302($state) {
    if ($state.running -and $state.hosts) {
        Say ("  302 已在接管 GitHub（进程 {0}，hosts 有条目）" -f ($state.procs -join ", ")) "DarkGray"
    } elseif ($state.running) {
        Say "  302 进程在跑，但 hosts 里没有 GitHub 条目——到 302 窗口里启用一次再重跑" "Yellow"
    } elseif ($state.exe) {
        Say "  拉起 302：$($state.exe)" "DarkGray"
        Start-Process -FilePath $state.exe -WorkingDirectory (Split-Path -Parent $state.exe) | Out-Null
        Start-Sleep -Seconds 6
    } else {
        return $false
    }
    # 最多等 90 秒，每 6 秒复测一次
    for ($i = 1; $i -le 15; $i++) {
        $r = Test-Url "https://raw.githubusercontent.com/$Repo/$Branch/windows/VERSION" 5000
        if ($r.ok) {
            Say ("  加速生效（第 {0} 次探测 {1}ms）" -f $i, $r.ms) Green
            return $true
        }
        Start-Sleep -Seconds 6
        Write-Host ("`r  等 302 生效… {0}s" -f ($i * 6)) -NoNewline
    }
    Write-Host ""
    return $false
}

function Install-302 {
    # 官方发布页里找 302 的下载包
    $page = "https://www.dogfight360.com/blog/18682/"
    Say "  本机没装 302，去官网发布页找安装包：$page" "DarkGray"
    try {
        $html = (Invoke-WebRequest -Uri $page -UseBasicParsing -TimeoutSec 40).Content
    } catch {
        return @{ ok = $false; err = "打不开官网发布页：$($_.Exception.Message)" }
    }
    $links = [regex]::Matches($html, 'href="([^"]+\.(zip|7z|exe))"') | ForEach-Object { $_.Groups[1].Value } |
        Where-Object { $_ -match '302|steamcommunity' } | Select-Object -Unique
    if (-not $links) {
        return @{ ok = $false; err = "发布页里没找到 302 的安装包链接，请手动下载安装后重跑本脚本" }
    }
    $url = $links[0]
    if ($url -notmatch '^https?://') { $url = ([uri]$page).Scheme + "://" + ([uri]$page).Host + $url }
    $tmp = Join-Path $env:TEMP ("kb302-" + $script:Stamp)
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    $file = Join-Path $tmp (Split-Path -Leaf $url)
    Say "  下载 302：$url" "DarkGray"
    Save-Remote-Url $url $file "302" | Out-Null
    if ($file -match '\.exe$') {
        Start-Process -FilePath $file | Out-Null
        return @{ ok = $true; exe = $file; note = "已启动安装器，装完记得勾选启用，然后重跑本脚本" }
    }
    try { Expand-Archive -LiteralPath $file -DestinationPath $tmp -Force } catch {
        return @{ ok = $false; err = "解压失败：$($_.Exception.Message)" }
    }
    $exe = Get-ChildItem -LiteralPath $tmp -Recurse -Filter "steamcommunity_302.exe" -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if (-not $exe) { return @{ ok = $false; err = "包里没找到 steamcommunity_302.exe" } }
    return @{ ok = $true; exe = $exe.FullName; note = "已解压到 $tmp" }
}

function Save-Remote-Url($url, $outFile, $label) {
    $req = [Net.HttpWebRequest]::Create($url)
    $req.UserAgent = $script:UA
    $req.Timeout = 30000
    $resp = $req.GetResponse()
    $total = $resp.ContentLength
    $in = $resp.GetResponseStream()
    $fs = [IO.File]::Create($outFile)
    $buf = New-Object byte[] 131072
    $got = 0
    while (($n = $in.Read($buf, 0, $buf.Length)) -gt 0) {
        $fs.Write($buf, 0, $n); $got += $n
        Bar $label $got $total
    }
    $fs.Close(); $in.Close(); $resp.Close()
    Write-Progress -Id 2 -Activity $label -Completed
    Write-Host ""
    return $got
}

# ---------------------------------------------------------------- 本机探测
function Find-KbProcess {
    $procs = @()
    try {
        $procs = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
            Where-Object { $_.CommandLine -and $_.CommandLine -match 'kbpanel\.py' }
    } catch { }
    $portHit = @()
    foreach ($p in @(8000, 8090, 8080)) {
        try {
            $t = Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue
            if ($t) { $portHit += $p }
        } catch { }
    }
    $info = @{ running = ($procs.Count -gt 0 -or $portHit.Count -gt 0); byCmd = @($procs).Count;
        pids = @(); ports = $portHit; exe = "" }
    foreach ($p in $procs) { $info.pids += $p.ProcessId; if (-not $info.exe) { $info.exe = $p.ExecutablePath } }
    # 端口在听但查不到命令行（权限不够时常见）：用端口反查 PID，也算在跑
    if ($info.pids.Count -eq 0) {
        foreach ($p in $portHit) {
            try {
                $c = Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
                if ($c -and $c.OwningProcess) { $info.pids += [int]$c.OwningProcess }
            } catch { }
        }
    }
    return $info
}

function Ver-Compare($a, $b) {
    # a > b 返回 1，相等 0，小于 -1
    try {
        $va = [version]([string]$a)
        $vb = [version]([string]$b)
        if ($va -gt $vb) { return 1 }
        if ($va -lt $vb) { return -1 }
        return 0
    } catch {
        if ([string]$a -eq [string]$b) { return 0 }
        return 1
    }
}

function Test-KbRoot($p) {
    if (-not $p) { return $false }
    return (Test-Path -LiteralPath (Join-Path $p "app\kbpanel.py"))
}

function Find-KbDir($hint) {
    $cands = New-Object System.Collections.ArrayList
    if ($Dir) { [void]$cands.Add($Dir) }
    if ($hint) { foreach ($h in $hint) { if ($h) { [void]$cands.Add($h) } } }
    $mark = Join-Path $env:LOCALAPPDATA "KBConsole\data\bootstrap.json"
    if (Test-Path -LiteralPath $mark) {
        try { [void]$cands.Add((Get-Content -Raw -Encoding UTF8 $mark | ConvertFrom-Json).dir) } catch { }
    }
    foreach ($p in @(
            (Join-Path $env:LOCALAPPDATA "KBConsole"),
            "C:\KBConsole",
            "D:\KBConsole",
            "E:\KBConsole",
            (Join-Path $env:ProgramFiles "KBConsole"),
            (Join-Path ${env:ProgramFiles(x86)} "KBConsole"),
            (Join-Path $env:USERPROFILE "KBConsole"))) {
        if ($p) { [void]$cands.Add($p) }
    }
    foreach ($c in $cands) {
        if ($c -and (Test-KbRoot $c)) { return $c }
    }
    # 再扫一层常见盘符下的 KBConsole*
    foreach ($d in (Get-PSDrive -PSProvider FileSystem -ErrorAction SilentlyContinue | Where-Object { $_.Used -ne $null })) {
        try {
            $hit = Get-ChildItem -LiteralPath ($d.Root) -Directory -ErrorAction SilentlyContinue |
                Where-Object { $_.Name -match '^KBConsole' } |
                Where-Object { Test-KbRoot $_.FullName } | Select-Object -First 1
            if ($hit) { return $hit.FullName }
        } catch { }
    }
    return ""
}

function Get-KbVersion($root) {
    try {
        $m = Select-String -LiteralPath (Join-Path $root "app\kbpanel.py") -Pattern 'APP_VER\s*=\s*"([\d.]+)"' |
            Select-Object -First 1
        return $m.Matches.Groups[1].Value
    } catch { return "" }
}

# ---------------------------------------------------------------- 动作
function Do-Install($kbDir) {
    $man = (Get-Raw "windows/updates/latest.json") | ForEach-Object { [Text.Encoding]::UTF8.GetString($_) } | ConvertFrom-Json
    $ver = [string]$man.ver
    if (-not $ver) { throw "远端 latest.json 里没有 ver 字段" }
    $insFile = "kbconsole-installer-$ver.zip"
    $ins = $null
    try {
        $ins = ([Text.Encoding]::UTF8.GetString((Get-Raw "windows/updates/installer.json"))) | ConvertFrom-Json
    } catch { $ins = $null }
    if ($ins -and $ins.file) { $insFile = [string]$ins.file }
    $insDir = "windows/packages"
    if ($ins -and $ins.path) { $insDir = ([string]$ins.path).Trim('/') }

    $tmp = Join-Path $env:TEMP ("kb-install-" + $script:Stamp)
    New-Item -ItemType Directory -Force -Path $tmp | Out-Null
    $zip = Join-Path $tmp $insFile
    Say "  下载安装包 $insFile" "DarkGray"
    try {
        Save-Remote "$insDir/$insFile" $zip "安装包" | Out-Null
    } catch {
        Say "  $insDir 下没取到，换 windows/dist 再试" "DarkYellow"
        Save-Remote "windows/dist/$insFile" $zip "安装包" | Out-Null
    }
    if ($ins -and $ins.sha256) {
        $got = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash.ToLower()
        if ($got -ne ([string]$ins.sha256).ToLower()) { throw "安装包 sha256 对不上：$got" }
        Say "  校验通过（sha256 $($got.Substring(0,16))…）" Green
    }
    Say "  解压到 $tmp" "DarkGray"
    $stage = Join-Path $tmp "pkg"
    Expand-Archive -LiteralPath $zip -DestinationPath $stage -Force

    if (-not $kbDir) { $kbDir = Join-Path $env:LOCALAPPDATA "KBConsole" }
    $log = Join-Path $tmp "install.log"
    Say "  安装到 $kbDir（端口 $SitePort / $AdminPort）" "DarkGray"
    $bat = Join-Path $stage "install.bat"
    if (Test-Path -LiteralPath $bat) {
        $argLine = "/auto /dir:`"$kbDir`" /siteport:$SitePort /adminport:$AdminPort"
        $p = Start-Process -FilePath "cmd.exe" -ArgumentList "/c `"`"$bat`" $argLine > `"$log`" 2>&1`"" -Wait -PassThru -WindowStyle Hidden
        $code = $p.ExitCode
    } else {
        $ps1 = Join-Path $stage "install.ps1"
        if (-not (Test-Path -LiteralPath $ps1)) { throw "安装包里既没有 install.bat 也没有 install.ps1" }
        $p = Start-Process -FilePath "powershell.exe" -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$ps1`"", "-Dir", "`"$kbDir`"", "-SitePort", "$SitePort", "-AdminPort", "$AdminPort", "-Force") -Wait -PassThru -WindowStyle Hidden -RedirectStandardOutput $log -RedirectStandardError ($log + ".err")
        $code = $p.ExitCode
    }
    $tail = @()
    foreach ($f in @($log, ($log + ".err"))) {
        if (Test-Path -LiteralPath $f) { $tail += (Get-Content -LiteralPath $f -Tail 12 -ErrorAction SilentlyContinue) }
    }
    $tail | ForEach-Object { Say "    $_" "DarkGray" }
    if ($code -ne 0) { throw "安装脚本退出码 $code（日志 $log）" }
    return @{ dir = $kbDir; ver = $ver; log = $log; exit = $code }
}

function Do-Update($kbDir) {
    $script = Join-Path $kbDir "一键更新.ps1"
    if (-not (Test-Path -LiteralPath $script)) { return @{ ok = $false; msg = "安装目录里没有 一键更新.ps1，跳过（可用安装包覆盖升级）" } }
    $log = Join-Path $env:TEMP ("kb-update-" + $script:Stamp + ".log")
    $ps = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$script`"", "-Repo", $Repo, "-Branch", $Branch, "-Path", "windows/updates")
    if ($Token) { $ps += @("-Token", $Token) }
    if ($Force) { $ps += "-Force" }
    Say "  执行 一键更新.ps1（输出实时显示，同时写 $log）" "DarkGray"
    $out = & powershell.exe @ps 2>&1
    $code = $LASTEXITCODE
    $out | ForEach-Object { Write-Host $_ ; $_ | Out-File -FilePath $log -Append -Encoding UTF8 }
    $tail = @()
    if (Test-Path -LiteralPath $log) { $tail = Get-Content -LiteralPath $log -Tail 20 }
    foreach ($l in $tail) { if ($l -match '已经是最新') { $script:Result.update.uptodate = $true } }
    return @{ ok = ($code -eq 0); log = $log; exit = $code; tail = $tail }
}

function Get-Access($kbDir) {
    $tokFile = Join-Path $kbDir "data\admin.token"
    $user = "admin"; $pass = ""
    if (Test-Path -LiteralPath $tokFile) {
        $line = (Get-Content -LiteralPath $tokFile -Raw -ErrorAction SilentlyContinue).Trim()
        $user, $pass = $line.Split(":", 2)
    }
    $conf = Join-Path $kbDir "data\config.json"
    $sp = $SitePort; $ap = $AdminPort
    if (Test-Path -LiteralPath $conf) {
        try {
            $c = Get-Content -Raw -Encoding UTF8 $conf | ConvertFrom-Json
            if ($c.site_port) { $sp = [int]$c.site_port }
            if ($c.admin_port) { $ap = [int]$c.admin_port }
        } catch { }
    }
    $ip = ""
    try {
        $def = Get-NetRoute -DestinationPrefix "0.0.0.0/0" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($def) {
            $ip = (Get-NetIPAddress -InterfaceIndex $def.ifIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue |
                    Where-Object { $_.IPAddress -notmatch '^(127\.|169\.254\.)' } | Select-Object -First 1).IPAddress
        }
    } catch { }
    if (-not $ip) {
        $ip = (Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
                Where-Object { $_.IPAddress -notmatch '^(127\.|169\.254\.)' } | Select-Object -First 1).IPAddress
    }
    $listen = @{}
    foreach ($p in @($sp, $ap)) {
        try { $listen["$p"] = [bool](Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue) } catch { $listen["$p"] = $false }
    }
    return @{ user = $user; pass = $pass; site = "http://$ip`:$sp/"; siteLocal = "http://127.0.0.1:$sp/";
        admin = "http://$ip`:$ap/"; adminLocal = "http://127.0.0.1:$ap/"; ip = $ip; listen = $listen }
}

function Save-Result($kbDir) {
    $json = $script:Result | ConvertTo-Json -Depth 6
    $paths = @()
    if ($kbDir) {
        $d = Join-Path $kbDir "data"
        if (Test-Path -LiteralPath $d) {
            $f = Join-Path $d ("bootstrap-" + $script:Stamp + ".json")
            $json | Set-Content -LiteralPath $f -Encoding UTF8
            $paths += $f
            # 记住目录，下次直接找到
            @{ dir = $kbDir; at = (Get-Date -Format "yyyy-MM-dd HH:mm:ss") } | ConvertTo-Json |
                Set-Content -LiteralPath (Join-Path $d "bootstrap.json") -Encoding UTF8
        }
    }
    try {
        $pd = Join-Path $env:ProgramData "KBConsole"
        New-Item -ItemType Directory -Force -Path $pd | Out-Null
        $f2 = Join-Path $pd "bootstrap-last.json"
        $json | Set-Content -LiteralPath $f2 -Encoding UTF8
        $paths += $f2
    } catch { }
    return $paths
}

# ---------------------------------------------------------------- 主流程
Write-Host ""
Say "运维知识库 · Windows 一键安装/更新" "White"
Say ("主机 {0} · 仓库 {1}@{2} · 时间 {3}" -f $env:COMPUTERNAME, $Repo, $Branch, (Get-Date -Format "yyyy-MM-dd HH:mm:ss")) "DarkGray"

try {
Step "检查 GitHub 连通性"
$net = Get-NetStatus
$script:Result.net = @{ ok = $net.ok; count = $net.count; detail = $net.detail }

if (-not $net.ok) {
    if ($Skip302) {
        Say "  GitHub 不通，但按要求跳过了 302，后面多半会失败" "Yellow"
    } else {
        Say "  GitHub 不通，开始找 steamcommunity_302 加速" "Yellow"
        $st = Get-302State
        $script:Result.g302 = @{ running = $st.running; hosts = $st.hosts; procs = ($st.procs -join ","); exe = $st.exe }
        if (-not $st.running -and -not $st.exe) {
            $r302 = Install-302
            $script:Result.g302.install = $r302
            if ($r302.ok -and $r302.exe) {
                if ($r302.note) { Say "  $($r302.note)" "Yellow" }
                $st = Get-302State
            } else {
                Say "  302 自动装不上：$($r302.err)" "Red"
                Say "  手动装一下（官网发布页 https://www.dogfight360.com/blog/18682/），开启后重跑本脚本" "Red"
            }
        } else {
            Say ("  本机已有 302：运行={0} · hosts={1}" -f $st.running, $st.hosts) "DarkGray"
        }
        if (Start-302 $st) { $net = Get-NetStatus }
        if (-not $net.ok) { Say "  仍然不通，继续尝试（下载环节可能失败）" "Red" }
    }
}

Step "检查知识库进程"
$proc = Find-KbProcess
$script:Result.process = $proc
if ($proc.running) {
    Say ("  在跑：PID {0}" -f ($proc.pids -join ", ")) Green
} else {
    Say "  没有 kbpanel.py 进程" "DarkGray"
}
if ($proc.ports.Count -gt 0) { Say ("  端口在听：{0}" -f ($proc.ports -join ", ")) "DarkGray" }

Step "定位安装目录"
$hint = @()
if ($proc.exe) { $hint += (Split-Path -Parent (Split-Path -Parent $proc.exe)) }
$kbDir = Find-KbDir $hint
if ($kbDir) {
    Say "  已安装：$kbDir（版本 $(Get-KbVersion $kbDir)）" Green
} else {
    Say "  没找到已安装的知识库" "DarkGray"
}
$script:Result.dir = $kbDir
$script:Result.dirVer = if ($kbDir) { Get-KbVersion $kbDir } else { "" }

if ($CheckOnly) {
    Step "体检结束（-CheckOnly，不动文件）"
    $script:Result.action = "check"
    $script:Result.status = if ($kbDir) { "installed" } else { "not-installed" }
    if ($kbDir) { $script:Result.access = Get-Access $kbDir }
    $script:Result.steps += "体检模式，未做任何修改"
} else {
    if (-not $kbDir) {
        Step "未安装 → 走自动安装"
        $script:Result.action = "install"
        $ins = Do-Install ""
        $kbDir = $ins.dir
        $script:Result.install = $ins
        $script:Result.dir = $kbDir
    } else {
        Step "已安装 → 检查版本"
        $script:Result.action = "update"
        $cur = Get-KbVersion $kbDir
        $man = $null
        try { $man = ([Text.Encoding]::UTF8.GetString((Get-Raw "windows/updates/latest.json"))) | ConvertFrom-Json } catch { }
        $remote = if ($man) { [string]$man.ver } else { "" }
        Say "  本地 $cur · 远端 $remote" "DarkGray"
        if (-not $NoUpdate) {
            $needUpd = $true
            if (-not $Force -and $remote) {
                $cmp = Ver-Compare $remote $cur
                if ($cmp -le 0) { $needUpd = $false }
            }
            if (-not $needUpd) {
                Say "  已是最新，跳过下载" Green
                $script:Result.update = @{ ok = $true; from = $cur; to = $cur; uptodate = $true }
            } else {
                Step "执行升级"
                $u = Do-Update $kbDir
                $script:Result.update = @{ ok = $u.ok; from = $cur; to = (Get-KbVersion $kbDir); log = $u.log; exit = $u.exit; msg = $u.msg }
            }
        } else {
            Say "  -NoUpdate：不动" "DarkGray"
            $script:Result.update = @{ ok = $true; from = $cur; to = $cur; skipped = $true }
        }
    }

    Step "等进程起来"
    $okRun = $false
    for ($i = 1; $i -le 20; $i++) {
        $p2 = Find-KbProcess
        if ($p2.running) { $okRun = $true; $script:Result.process = $p2; break }
        Write-Host ("`r  等待启动… {0}s" -f (($i - 1) * 3)) -NoNewline
        Start-Sleep -Seconds 3
    }
    Write-Host ""
    if ($okRun) { Say "  进程已就绪（PID $($script:Result.process.pids -join ', ')）" Green }
    else { Say "  没等到进程，稍后看 安装信息.txt 与 data\panel.log" "Yellow" }

    Step "汇总结果"
    $acc = Get-Access $kbDir
    $script:Result.access = $acc
    $script:Result.status = "done"
}

} catch {
    $script:Result.status = "failed"
    $script:Result.error = $_.Exception.Message
    Say ""
    Say ("出错了：" + $_.Exception.Message) "Red"
    try { Say ("位置：" + $_.InvocationInfo.PositionMessage) "DarkGray" } catch { }
    Write-Log ("ERROR " + $_.ScriptStackTrace)
}

$paths = Save-Result $kbDir
Done-Progress
$script:Result.savedTo = $paths

# ---------------------------------------------------------------- 输出
Write-Host ""
Write-Host "==================== 结果 ====================" -ForegroundColor White
if ($script:Result.access -and $script:Result.access.Count -gt 0) {
    $a = $script:Result.access
    Say ("站点（局域网）     {0}" -f $a.site) "Green"
    Say ("站点（本机）       {0}" -f $a.siteLocal) "Gray"
    Say ("管理面板（局域网） {0}" -f $a.admin) "Green"
    Say ("管理面板（本机）   {0}" -f $a.adminLocal) "Gray"
    Say ("账号               {0}" -f $a.user) "Gray"
    Say ("密码               {0}" -f $a.pass) "Yellow"
    foreach ($k in $a.listen.Keys) {
        $st = if ($a.listen[$k]) { "在听" } else { "没听" }
        Say ("端口 {0,-6}        {1}" -f $k, $st) "Gray"
    }
} else {
    Say "没有可用的地址信息（安装未完成）" "Yellow"
}
$r = $script:Result
if ($r.action -eq "install") { Say ("安装               {0}（版本 {1}）" -f $r.dir, $r.install.ver) "Gray" }
if ($r.action -eq "update") {
    $u = $r.update
    if ($u.uptodate) { Say ("更新               已是最新 {0}" -f $u.from) "Green" }
    elseif ($u.skipped) { Say "更新               已跳过（-NoUpdate）" "Gray" }
    else { Say ("更新               {0} → {1}（{2}）" -f $u.from, $u.to, $(if ($u.ok) { "成功" } else { "失败，见日志" })) $(if ($u.ok) { "Green" } else { "Red" }) }
}
Say ("结果文件           {0}" -f (($paths -join " ; "))) "DarkGray"
Say ("日志               {0}" -f $script:LogFile) "DarkGray"
Write-Host "=============================================" -ForegroundColor White
Write-Host ""

if ($script:Result.error) { exit 1 }
exit 0
