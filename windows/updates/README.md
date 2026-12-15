# windows/updates

Windows 客户端的更新清单目录，客户端「检查更新」与面板「版本与更新」都读这里的 `latest.json`。

- `latest.json`：`ver` / `date` / `file` / `size` / `sha256` / `notes` / `hint`，由 `发布更新.ps1` 生成并上传
- 包体本身在 `windows/dist/`，两者的 `file` 字段对得上即可
- 旧版客户端默认目录是 `updates`，代码里保留了这个路径的兜底，改目录不会让老机器失联
