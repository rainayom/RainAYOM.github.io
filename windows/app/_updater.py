# -*- coding: utf-8 -*-
"""一键升级的落盘执行器（由 kbpanel.update_apply 以分离进程拉起）。

用法：
    pythonw.exe app\\_updater.py <stage目录> <备份目录> <旧进程PID> <面板端口> <目标版本>

做的事：等旧进程退出 → 覆盖 app / manual / README / RELEASE → 启动面板 → 探活
→ 版本对不上就回滚到备份。全过程写 data\\update.log，结果写 data\\update.json。
"""
import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LOG = DATA / "update.log"
RESULT = DATA / "update.json"


def log(msg: str) -> None:
    line = "%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg)
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line)
    except OSError:
        pass


def save_result(**kw) -> None:
    try:
        kw["at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        RESULT.write_text(json.dumps(kw, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def port_open(port: int) -> bool:
    s = socket.socket()
    s.settimeout(0.6)
    try:
        return s.connect_ex(("127.0.0.1", port)) == 0
    except OSError:
        return False
    finally:
        s.close()


def wait_port(port: int, want: bool, seconds: float) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        if port_open(port) == want:
            return True
        time.sleep(0.5)
    return port_open(port) == want


def token_line() -> str:
    try:
        for ln in (DATA / "admin.token").read_text(encoding="utf-8").splitlines():
            if ln.strip():
                return ln.strip()
    except OSError:
        pass
    return ""


def probe_ver(port: int) -> str:
    tok = token_line()
    if not tok:
        return ""
    hdr = {"Authorization": "Basic " + base64.b64encode(tok.encode("utf-8")).decode()}
    try:
        req = urllib.request.Request("http://127.0.0.1:%d/api/me" % port, headers=hdr)
        with urllib.request.urlopen(req, timeout=4) as r:
            return str(json.loads(r.read().decode("utf-8")).get("ver") or "")
    except Exception:
        return ""


def start_panel() -> None:
    pyw = ROOT / "runtime" / "pythonw.exe"
    exe = str(pyw) if pyw.is_file() else sys.executable
    subprocess.Popen([exe, str(ROOT / "app" / "kbpanel.py")], cwd=str(ROOT),
                     creationflags=0x00000008 | 0x00000200)   # DETACHED | NEW_PROCESS_GROUP
    log("已拉起新进程：%s" % exe)


def kill_pid(pid: int) -> None:
    if pid <= 0:
        return
    try:
        subprocess.run(["taskkill", "/F", "/PID", str(pid)],
                       capture_output=True, timeout=20)
        log("已请求结束旧进程 %d" % pid)
    except Exception as e:
        log("结束旧进程失败：%r" % (e,))


def overlay(src: Path, dst: Path) -> None:
    if not src.exists():
        return
    if src.is_dir():
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def apply(stage: Path, bak: Path) -> list:
    done = []
    for name in ("app", "manual"):
        src = stage / name
        if src.is_dir():
            overlay(src, ROOT / name)
            done.append(name)
    for name in ("README.md", "RELEASE.md"):
        if (stage / name).is_file():
            overlay(stage / name, ROOT / name)
            done.append(name)
    return done


def restore(bak: Path) -> list:
    done = []
    for name in ("app", "manual"):
        src = bak / name
        if src.is_dir():
            tgt = ROOT / name
            if tgt.is_dir():
                shutil.rmtree(tgt, ignore_errors=True)
            shutil.copytree(src, tgt)
            done.append(name)
    for name in ("README.md", "RELEASE.md"):
        if (bak / name).is_file():
            overlay(bak / name, ROOT / name)
            done.append(name)
    return done


def main() -> int:
    if len(sys.argv) < 6:
        log("参数不足：%s" % sys.argv)
        return 2
    stage = Path(sys.argv[1])
    bak = Path(sys.argv[2])
    old_pid = int(sys.argv[3] or 0)
    port = int(sys.argv[4] or 8090)
    want = sys.argv[5].strip()
    log("=== 开始升级到 %s（stage=%s，旧 PID=%s，端口=%d）" % (want, stage, old_pid, port))
    time.sleep(2)                      # 让 HTTP 响应先写回浏览器
    kill_pid(old_pid)
    if not wait_port(port, False, 25):
        log("旧进程端口 %d 还没释放，中止升级（没动任何文件）" % port)
        save_result(ok=False, ver=want, stage="port_busy", msg="旧进程没退出，升级未执行")
        return 3
    try:
        touched = apply(stage, bak)
        log("已覆盖：%s" % "、".join(touched))
    except Exception as e:
        log("覆盖失败：%r，开始回滚" % (e,))
        restore(bak)
        start_panel()
        save_result(ok=False, ver=want, stage="copy", msg="覆盖失败，已回滚：%r" % (e,))
        return 4
    start_panel()
    if not wait_port(port, True, 45):
        log("新进程没起来，回滚")
        restore(bak)
        kill_pid(0)
        time.sleep(1)
        start_panel()
        wait_port(port, True, 30)
        save_result(ok=False, ver=want, stage="boot", msg="新版本没起来，已回滚到升级前")
        return 5
    got = probe_ver(port) or probed_after_wait(port)
    log("探活读到的版本：%s（期望 %s）" % (got or "?", want))
    if got and got != want:
        log("版本对不上，回滚")
        restore(bak)
        kill_pid(0)
        time.sleep(1)
        start_panel()
        wait_port(port, True, 30)
        save_result(ok=False, ver=want, got=got, stage="verify",
                    msg="跑起来的版本是 %s，与期望的 %s 不符，已回滚" % (got, want))
        return 6
    try:
        shutil.rmtree(stage, ignore_errors=True)
    except OSError:
        pass
    log("=== 升级完成：%s" % want)
    save_result(ok=True, ver=want, got=got, stage="done", msg="已升级到 %s" % want)
    return 0


def probed_after_wait(port: int) -> str:
    for _ in range(10):
        time.sleep(1)
        v = probe_ver(port)
        if v:
            return v
    return ""


if __name__ == "__main__":
    sys.exit(main())
