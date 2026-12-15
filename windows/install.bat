@echo off
rem 运维知识库控制台 v1.5.0 - Windows 安装向导
rem 双击即用；支持命令行参数，见 install.bat /?
chcp 936 >nul
setlocal EnableExtensions
cd /d "%~dp0"
title 运维知识库控制台 v1.5.0 - 安装向导

set "HERE=%~dp0"
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not exist "%PS%" set "PS=powershell.exe"
rem 默认装到非系统盘：优先 D:，其次 E:/F:/G:，都没有才退回用户目录
set "DEFDIR="
for %%d in (D E F G) do if not defined DEFDIR if exist "%%d:\" set "DEFDIR=%%d:\KBConsole"
if not defined DEFDIR set "DEFDIR=%LOCALAPPDATA%\KBConsole"
set "MODE="
set "DIR="
set "SP="
set "AP="
set "SMB="
set "NOSTART="
set "NOSIC="
set "SILENT="

if not exist "%HERE%app\kbpanel.py" (
    echo [错误] 找不到 app\kbpanel.py。
    echo        请在解压后的完整目录里运行本文件，不要单独拷走 bat。
    echo.
    pause
    exit /b 1
)

net session >nul 2>&1
if errorlevel 1 (set "ISADMIN=0") else (set "ISADMIN=1")

:PARSE
set A=%~1
if not defined A if defined MODE goto RUN
if not defined A goto MENU
set A=%A:"=%
if /i "%A%"=="/?" goto USAGE
if /i "%A%"=="/help" goto USAGE
if /i "%A%"=="/auto" (set "MODE=auto" & set "SILENT=1" & shift & goto PARSE)
if /i "%A%"=="/online" (set "MODE=online" & set "SILENT=1" & shift & goto PARSE)
if /i "%A%"=="/offline" (set "MODE=offline" & set "SILENT=1" & shift & goto PARSE)
if /i "%A%"=="/uninstall" (set "MODE=uninstall" & set "SILENT=1" & shift & goto PARSE)
if /i "%A%"=="/purge" (set "MODE=purge" & set "SILENT=1" & shift & goto PARSE)
if /i "%A%"=="/smb" (set "SMB=1" & shift & goto PARSE)
if /i "%A%"=="/nosmb" (set "SMB=0" & shift & goto PARSE)
if /i "%A%"=="/nostart" (set "NOSTART=1" & shift & goto PARSE)
if /i "%A%"=="/noshortcut" (set "NOSIC=1" & shift & goto PARSE)
if /i "%A%"=="/dry" (set "DRY=1" & shift & goto PARSE)
if /i "%A:~0,5%"=="/dir:" (set "DIR=%A:~5%" & shift & goto PARSE)
if /i "%A:~0,10%"=="/siteport:" (set "SP=%A:~10%" & shift & goto PARSE)
if /i "%A:~0,11%"=="/adminport:" (set "AP=%A:~11%" & shift & goto PARSE)
echo [错误] 不认识的参数：%A%
echo 运行 install.bat /? 查看用法。
pause
exit /b 2

:USAGE
cls
echo 运维知识库控制台 v1.5.0 - 安装向导
echo.
echo 双击不带参数  : 打开菜单，选 1 即一键安装
echo.
echo 命令行参数（可组合）:
echo   /auto            一键安装，自动判断离线/在线，不询问
echo   /online          强制在线安装
echo   /offline         强制离线安装
echo   /uninstall       卸载，保留 docs 与 data
echo   /purge           彻底卸载，连文档数据一起删（仍会二次确认）
echo   /dir:PATH        安装目录，默认 D:\KBConsole（无 D 盘自动用 E:）
echo   /siteport:N      知识库站点端口，默认 8000
echo   /adminport:N     管理面板端口，默认 8090
echo   /smb             安装后创建 SMB 共享（需管理员）
echo   /nosmb           不创建 SMB 共享（默认创建）
echo   /nostart         装完不启动托盘
echo   /noshortcut      不建桌面与开始菜单快捷方式
echo.
echo 例子:
echo   install.bat /auto
echo   install.bat /auto /dir:D:\KBConsole /siteport:8080 /adminport:8090 /smb
echo   install.bat /offline /nostart
echo.
pause
exit /b 0

:MENU
call :HEADER
echo   [1] 一键安装        推荐，有离线包就离线装，否则在线装
echo   [2] 在线安装        机器能上网，自动装 Python 依赖
echo   [3] 离线安装        完全断网可装，用包内 Python
echo   [4] 自定义安装      选目录、端口、SMB 共享
echo   [5] 卸载            保留文档与数据
echo   [6] 彻底卸载        连文档、数据、配置一起删
if "%ISADMIN%"=="0" echo   [7] 以管理员身份重开   装 SMB 共享用
if "%ISADMIN%"=="1" echo   [7] 已以管理员运行
echo   [0] 退出
echo.
set "C="
set /p "C=请输入序号后回车 [1]: "
if not defined C set "C=1"
if "%C%"=="1" (set "MODE=auto" & goto RUN)
if "%C%"=="2" (set "MODE=online" & goto RUN)
if "%C%"=="3" (set "MODE=offline" & goto RUN)
if "%C%"=="4" goto CUSTOM
if "%C%"=="5" (set "MODE=uninstall" & goto NEEDDIR)
if "%C%"=="6" (set "MODE=purge" & goto NEEDDIR)
if "%C%"=="7" goto ELEVATE
if "%C%"=="0" exit /b 0
echo 序号无效，重新输入。
timeout /t 1 >nul
goto MENU

:ELEVATE
if "%ISADMIN%"=="1" (
    echo 已经是管理员权限，无需重开。
    timeout /t 2 >nul
    goto MENU
)
echo 正在申请管理员权限...
"%PS%" -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs" >nul 2>&1
if errorlevel 1 echo 提权失败，可右键 install.bat - 以管理员身份运行。
exit /b 0

:CUSTOM
call :HEADER
echo   自定义安装，直接回车用方括号里的默认值
echo.
set "T="
set /p "T=安装目录 [%DEFDIR%]: "
if defined T set "DIR=%T%"
if not defined DIR set "DIR=%DEFDIR%"
set "T="
set /p "T=知识库站点端口 [8000]: "
if defined T set "SP=%T%"
if not defined SP set "SP=8000"
set "T="
set /p "T=管理面板端口 [8090]: "
if defined T set "AP=%T%"
if not defined AP set "AP=8090"
set "T="
set /p "T=创建 SMB 共享，局域网直接编辑文档 (Y/n): "
if /i "%T%"=="n" (set "SMB=0") else (set "SMB=1")
set "MODE=auto"
goto RUN

:NEEDDIR
call :HEADER
echo   目标安装目录，直接回车用默认
echo.
set "T="
set /p "T=安装目录 [%DEFDIR%]: "
if defined T set "DIR=%T%"
if not defined DIR set "DIR=%DEFDIR%"
goto RUN

:RUN
if defined DRY (
    echo [dry] MODE=%MODE% DIR=%DIR% SP=%SP% AP=%AP% SMB=%SMB%
    exit /b 0
)
if not defined DIR set "DIR=%DEFDIR%"
if not defined SP set "SP=8000"
if not defined AP set "AP=8090"
if not defined SMB set "SMB=1"

if /i "%MODE%"=="auto" (
    if exist "%HERE%offline\runtime\python.exe" (set "MODE=offline") else (set "MODE=online")
)

if /i "%MODE%"=="uninstall" goto DO_UNINSTALL
if /i "%MODE%"=="purge" goto DO_PURGE

set "SCRIPT=install-online.ps1"
if /i "%MODE%"=="offline" set "SCRIPT=install-offline.ps1"
if /i "%MODE%"=="offline" if not exist "%HERE%offline\runtime\python.exe" (
    echo [错误] 这是在线包，里面没有 offline\runtime，请改用在线安装。
    pause
    exit /b 3
)

set "ARG=-Dir "%DIR%" -SitePort %SP% -AdminPort %AP%"
if "%SMB%"=="1" set "ARG=%ARG% -EnableSmb"
if defined NOSTART set "ARG=%ARG% -NoStart"
if defined NOSIC set "ARG=%ARG% -NoShortcut"

call :HEADER
echo   安装方式 : %MODE%
echo   安装目录 : %DIR%
echo   站点端口 : %SP%
echo   面板端口 : %AP%
echo   SMB 共享 : %SMB%
echo.
echo   开始安装，首次装依赖需要几分钟，请勿关窗口...
echo ----------------------------------------------------------------
echo.

"%PS%" -NoProfile -ExecutionPolicy Bypass -File "%HERE%%SCRIPT%" %ARG%
set "RC=%ERRORLEVEL%"

echo.
echo ----------------------------------------------------------------
if not "%RC%"=="0" (
    echo [失败] 安装脚本返回 %RC%
    echo        先看 manual\03-排障.md，或看 %DIR%\data\panel.log
    echo.
    pause
    exit /b %RC%
)
echo [完成] 知识库站点 : http://127.0.0.1:%SP%/
echo        管理面板   : http://127.0.0.1:%AP%/  账号 admin，密码在 %DIR%\data\admin.token
echo        托盘图标   : 任务栏右下角，右键可开关站点/SMB/自启
echo.
if defined SILENT exit /b 0
if defined NOSTART (
    echo 已按要求不启动托盘，需要时运行 "%DIR%\app\kbpanel.py" 或快捷方式。
    pause
    exit /b 0
)
set "T="
set /p "T=现在打开管理面板？(Y/n): "
if /i "%T%"=="n" exit /b 0
start "" "http://127.0.0.1:%AP%/"
exit /b 0

:DO_UNINSTALL
call :HEADER
echo   将卸载 %DIR%
echo   保留 docs 与 data，可随时重装回来。
echo.
"%PS%" -NoProfile -ExecutionPolicy Bypass -File "%HERE%uninstall.ps1" -Dir "%DIR%"
echo.
pause
exit /b 0

:DO_PURGE
call :HEADER
echo   将彻底删除 %DIR%，包括文档、数据、配置，不可恢复。
echo.
"%PS%" -NoProfile -ExecutionPolicy Bypass -File "%HERE%uninstall.ps1" -Dir "%DIR%" -Purge
echo.
pause
exit /b 0

:HEADER
cls
echo ================================================================
echo    运维知识库控制台  v1.5.0  Windows 安装向导
echo ================================================================
if "%ISADMIN%"=="0" echo    提示：当前非管理员，SMB 共享需管理员权限（菜单 7 可提权重开）
echo    默认安装目录：%DEFDIR%
echo.
exit /b 0