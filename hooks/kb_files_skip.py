"""构建期过滤：把代码 / 工程类文件挡在站点之外。

知识库放的是文档，不是代码仓库。SMB 同步偶尔会把整份工程目录搬进 docs
（比如 project/resume/resume 下的 jar、class、db.properties、user.sql），
mkdocs 默认会把这些非 md 文件原样复制进 site —— 8000 和 GitHub Pages 上都能直接下载，
db.properties 这类文件里往往写着数据库账号口令。

这里在 on_files 阶段把它们剔掉：磁盘上的源文件一个都不动，只是不进站点。
"""

# 无扩展名判断的代码/工程产物：类文件、配置、脚本、驱动
SKIP_EXT = (
    ".jar", ".war", ".ear", ".class", ".java", ".jsp", ".properties",
    ".sql", ".pyc", ".pyo", ".pyd", ".dll", ".so", ".dylib", ".exe",
    ".bat", ".cmd", ".ps1", ".sh", ".iml", ".lock",
)

# 目录级：IDE / 构建产物
SKIP_DIRS = ("__pycache__", ".idea", ".vscode", "node_modules", "target", "build", "out")


def _skip(uri):
    low = uri.lower()
    if low.endswith(SKIP_EXT):
        return True
    segs = low.split("/")
    return any(s in SKIP_DIRS for s in segs[:-1])


def on_files(files, config):
    from mkdocs.structure.files import Files

    kept, dropped = [], []
    for f in files:
        (dropped if _skip(f.src_uri) else kept).append(f)
    if dropped:
        exts = sorted({("." + f.src_uri.rsplit(".", 1)[-1].lower()) if "." in f.src_uri else "(无扩展名)"
                       for f in dropped})
        print("[files_skip] 跳过 %d 个代码/工程文件，不进站点：%s"
              % (len(dropped), " ".join(exts)))
    return Files(kept, config)
