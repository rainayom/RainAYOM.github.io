# 把 share-client\client.src.hta（UTF-8 源）转成 GBK 的 连接知识库共享.hta
# mshta 默认按系统 ANSI 代码页解析，中文必须存 GBK，否则乱码
param(
    [string]$Src = "",
    [string]$Out = ""
)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not $Src) { $Src = Join-Path $Root "share-client\client.src.hta" }
if (-not $Out) { $Out = Join-Path $Root "连接知识库共享.hta" }

$txt = [IO.File]::ReadAllText($Src, [Text.Encoding]::UTF8)
$gbk = [Text.Encoding]::GetEncoding(936)
[IO.File]::WriteAllText($Out, $txt, $gbk)

Write-Host ("生成 " + $Out + "  " + (Get-Item $Out).Length + " 字节")