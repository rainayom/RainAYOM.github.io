# updates/（兼容镜像，别当正式目录）

1.6.8 及更早的 Windows 客户端把更新目录写死成 `updates`，为了不让已装的机器掉线，这里保留一份同样的清单与包。

- 正式位置：`windows/updates/latest.json`、`windows/dist/kbconsole-<版本>.zip`
- 这两个文件由 `发布更新.ps1` 自动同步，不要手改
- 等所有客户端升到 1.6.9 以上（默认目录已是 `windows/updates`，且带旧路径兜底）后，可以删掉本目录
