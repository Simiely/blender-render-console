# -*- coding: utf-8 -*-
"""崩溃与界面回调异常的统一落盘。

为什么单独开一个模块（不塞进 gui_legacy）：

1. **打包版 windowed 模式下 stderr 无处可去**。tkinter 的按钮回调异常默认走
   `Tk.report_callback_exception` → 打印到 stderr → PyInstaller `--windowed` 下
   直接消失。用户看到的是"点了没反应"，日志里一个字都没有。
2. **线程异常同样静默**。渲染线程、读配置线程抛异常时，只有 `threading.excepthook`
   能兜住；默认实现也是往 stderr 写。
3. 落盘位置必须跟程序走（`layout.app_dir()`），和存档、日志同一个理念：
   换机器/绿色部署时整个目录带走，不在系统目录留垃圾。

纯标准库、不碰 tkinter —— 可以被单测直接覆盖（`tests/test_crashlog.py`）。
"""

import os
import sys
import time
import traceback

from . import layout

SUBDIR = "blender-render-console"


def crash_dir():
    """崩溃记录目录：程序目录下 `blender-render-console/`（与存档同层）。"""
    d = os.path.join(layout.app_dir(), SUBDIR)
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        return None
    return d


def record(kind, exc=None, text=None, extra=None):
    """写一条崩溃记录，返回文件路径；任何失败都静默返回 None。

    `kind` 只用于文件名与首行（`tk-callback` / `thread` / `uncaught`），
    `exc` 给异常对象（自动格式化 traceback），`text` 给已格式化的文本。
    **本函数绝不抛异常** —— 它本身是最后一道防线，再炸就没有意义了。
    """
    try:
        d = crash_dir()
        if d is None:
            return None
        stamp = time.strftime("%Y%m%d-%H%M%S")
        # kind 只该是内部常量，但它会进文件名 —— 净化一次，防止带 / \ : 之类的
        # 值把路径带出目录（防御性：这个函数本身绝不能抛/写错地方）
        safe_kind = "".join(c if (c.isalnum() or c in "-_") else "_"
                            for c in str(kind or "unknown"))[:40] or "unknown"
        # 同一秒内多次崩溃不要互相覆盖
        base = os.path.join(d, "crash-%s-%s" % (stamp, safe_kind))
        path, n = base + ".log", 1
        while os.path.exists(path):
            n += 1
            path = "%s-%d.log" % (base, n)

        if text is None:
            text = "".join(traceback.format_exception(
                type(exc), exc, exc.__traceback__)) if exc is not None else ""
        lines = [
            "时间：%s" % time.strftime("%Y-%m-%d %H:%M:%S"),
            "类型：%s" % kind,
            "版本：%s" % _version(),
            "Python：%s" % sys.version.replace("\n", " "),
            "平台：%s" % sys.platform,
        ]
        if extra:
            for k, v in extra.items():
                lines.append("%s：%s" % (k, v))
        lines.append("")
        lines.append(text.rstrip())
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        return path
    except Exception:                       # noqa: BLE001 —— 最后一道防线不许再抛
        return None


def _version():
    try:
        from . import __version__
        return __version__
    except Exception:
        return "?"


def install_global_hooks(on_error=None):
    """挂上 `sys.excepthook` / `threading.excepthook`，返回是否成功。

    `on_error(kind, exc, path)` 可选回调：让界面把"崩溃记录写到哪"显示在日志里。
    钩子链会保留原实现（先落盘再调原 hook），不改变 Python 默认的诊断输出。
    """
    ok = True
    try:
        old_sys = sys.excepthook

        def _sys_hook(exc_type, exc, tb):
            path = record("uncaught", text="".join(
                traceback.format_exception(exc_type, exc, tb)))
            if on_error:
                try:
                    on_error("uncaught", exc, path)
                except Exception:
                    pass
            try:
                old_sys(exc_type, exc, tb)
            except Exception:
                pass

        sys.excepthook = _sys_hook
    except Exception:
        ok = False

    try:
        import threading
        old_th = getattr(threading, "excepthook", None)

        def _th_hook(args):
            path = record("thread", text="".join(traceback.format_exception(
                args.exc_type, args.exc_value, args.exc_traceback)),
                extra={"线程": getattr(args.thread, "name", "?")})
            if on_error:
                try:
                    on_error("thread", args.exc_value, path)
                except Exception:
                    pass
            if old_th:
                try:
                    old_th(args)
                except Exception:
                    pass

        threading.excepthook = _th_hook
    except Exception:
        ok = False
    return ok
