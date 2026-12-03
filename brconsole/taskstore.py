# -*- coding: utf-8 -*-
"""待办任务的存档 —— 「开机后自动接着渲」的全部依据。

与 state.py 的分工：

| 文件 | 回答的问题 | 谁写 | 何时写 |
|---|---|---|---|
| `state.py`（`.render_state.json`） | 这个任务**跑到哪了** | 渲染循环 | 每渲完一帧 |
| `taskstore`（`pending.json`） | 这个任务**是什么** | 界面 | 点开始 / 跑完 / 点停止 |

**为什么不能只靠 state**：state 只是 JobConfig 的**子集** —— 它没有 `blender_exe`
（那是 RenderJob 的构造参数，压根不在 JobConfig 里），也没有 `max_frame_attempts` /
`max_no_progress_rounds` / `resolution_percentage`。光有它重建不出一个能跑的任务。

**为什么是「默认 True，只有主动停止才置 False」**：进程被强杀、系统掉电时**根本来不及
写文件**，所以「崩溃时打个标记」这种正向设计做不到。反向设计才行得通：

- 崩溃 / 掉电 → 存档原封不动 → 下次开机自动续跑 ✅
- 用户点「停止」→ 置 False → 不偷跑，但断点仍在，可手动继续 ✅
- 正常渲完 → 直接删档 ✅
"""

import json
import os
import tempfile
import time

from . import diskspace
from . import layout
from .core import JobConfig
from .state import JobState

STORE_VERSION = 1
FILENAME = "pending.json"
#: 「启动时自动续跑」的唯一来源。pending.json 里那份只是任务落盘时的快照，
#: 用户可能在还没有任何待办任务时就改了开关 —— 那份偏好必须存在这里。
PREFS_FILENAME = "prefs.json"
APP_DIRNAME = "blender-render-console"


def store_dir():
    """存档目录：**程序所在目录**下的 `blender-render-console/`（v0.13.1 起）。

    为什么从 `%LOCALAPPDATA%` 搬走：用户希望配置跟着程序走（换机器/绿色部署时
    整个目录一起带走），不要在系统目录里留下一堆看不见的文件。仍然**不放输出
    目录旁边** —— 开机自启时还不知道任务在哪，必须有一个跟工程/输出无关的
    固定位置能问出「有没有待办任务」，程序目录正好满足。

    迁移：若程序目录下还没有存档、但旧的 LOCALAPPDATA 目录里有，首次调用时
    整体搬过来（pending / queue / prefs），用户历史任务不丢；搬完原目录留空。
    只搬一次 —— 目标一旦有存档就不再碰旧目录，避免两边来回覆盖。

    优先级：`BRC_STORE_DIR`（demo/自检整体隔离） > `BRC_APP_DIR`（测试注入程序目录）
    > 自动探测（`layout.app_dir()`：打包=exe 目录，源码=仓库根）。
    """
    override = os.environ.get("BRC_STORE_DIR")
    if override:
        os.makedirs(override, exist_ok=True)
        return override

    target = os.path.join(layout.app_dir(), APP_DIRNAME)
    os.makedirs(target, exist_ok=True)

    # 一次性迁移旧存档：只有目标为空、且旧目录确实有文件时才搬。
    marker = os.path.join(target, ".migrated-from-localappdata")
    if not os.path.exists(marker):
        legacy = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        if legacy:
            legacy = os.path.join(legacy, APP_DIRNAME)
            if os.path.isdir(legacy) and legacy != target:
                names = (FILENAME, PREFS_FILENAME, "queue.json")
                if any(os.path.exists(os.path.join(legacy, n)) for n in names):
                    for n in names:
                        src, dst = os.path.join(legacy, n), os.path.join(target, n)
                        if os.path.exists(src) and not os.path.exists(dst):
                            try:
                                os.replace(src, dst)
                            except OSError:
                                # 跨盘/占用等情况下退回复制，保证不丢
                                import shutil
                                shutil.copy2(src, dst)
                    try:
                        with open(marker, "w", encoding="utf-8") as f:
                            f.write("")
                    except OSError:
                        pass
        else:
            try:
                with open(marker, "w", encoding="utf-8") as f:
                    f.write("")
            except OSError:
                pass
    return target


def pending_path():
    return os.path.join(store_dir(), FILENAME)


def prefs_path():
    return os.path.join(store_dir(), PREFS_FILENAME)


def autoresume_snapshot():
    """「启动时自动续跑」的用户偏好 → `(旗标, 原因)`。

    原因必须一起存：下次点开始写 pending 时若旗标是关的，`save()` 会把传进去的
    reason 记成 auto_reason —— 不带上真正的原因，开机日志就会说成"队列任务"，
    把"用户在界面上取消勾选"这件事抹掉。
    """
    try:
        with open(prefs_path(), "r", encoding="utf-8") as f:
            rec = json.load(f)
        return bool(rec.get("autoresume", True)), str(rec.get("auto_reason") or "")
    except (OSError, ValueError, AttributeError):
        return True, ""


def autoresume_preference():
    """只要旗标的便捷入口。读不到一律当 True（宁可续跑也别静默丢任务）。"""
    return autoresume_snapshot()[0]


def _save_preference(flag, reason=""):
    path = prefs_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".brc-pref-", suffix=".tmp",
                               dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"autoresume": bool(flag),
                       "auto_reason": "" if flag else str(reason or "")},
                      f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
        return True
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        return False


# ---------------- 存 / 取 ----------------
def save(cfg, blender_exe, autoresume=True, reason=""):
    """写入（或覆盖）当前待办任务。原子落盘，返回存档路径。

    ⚠️ 覆盖是**有意的**：只保留一个"当前任务"。渲染是独占 GPU 的重活，
    排队多个任务既没法并发也没意义，反而让「开机后续哪个」变得不确定。
    """
    path = pending_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    rec = {
        "version": STORE_VERSION,
        "created": round(time.time(), 3),
        "updated": round(time.time(), 3),
        "blender_exe": blender_exe or "",
        "autoresume": bool(autoresume),
        "auto_reason": "" if autoresume else (reason or ""),
        "config": cfg.to_dict(),
    }
    fd, tmp = tempfile.mkstemp(prefix=".brc-task-", suffix=".tmp", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rec, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        raise
    return path


def load():
    """读存档。不存在 / 坏掉 / 版本不认识都返回 None（宁可当没有，也别让程序起不来）。"""
    path = pending_path()
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(rec, dict) or not isinstance(rec.get("config"), dict):
        return None
    if rec.get("version") != STORE_VERSION:
        return None
    rec.setdefault("autoresume", True)
    rec.setdefault("auto_reason", "")
    rec.setdefault("blender_exe", "")
    return rec


def clear():
    """删掉存档（任务正常结束）。删不掉不抛异常 —— 顶多多一次空跑。"""
    try:
        os.remove(pending_path())
        return True
    except OSError:
        return False


def set_autoresume(flag, reason=""):
    """改「启动时自动续跑」——**全项目唯一的写入口**。

    先写 `prefs.json`（用户偏好，即使还没有待办任务也生效），再改 pending.json 里
    任务快照上的那份并记下 `reason`。返回值仍表示"有没有真的改到存档"，没存档时
    返回 False，但偏好已经记下 —— 下次点开始写 pending 时会带上它。

    只改这两个字段、**不整份重写 config**，是为了不碰任务定义 —— 万一用户改了界面上的
    参数但还没点开始，存档里的任务定义仍应是"上次真正跑的那个"。

    `reason` 会记进存档。开机续跑那一步**没人在旁边看着**，日志里必须能说清
    "为什么这次不自动跑"，否则用户只看到一个静默的窗口，无从判断。
    ⚠️ 每次调用都**整条重写**这个字段（而不是"没传就保留旧值"）：留着上一条原因，
    下次因为别的原因关掉自动续跑时，日志会把旧原因当成新原因报出来 —— 那比没有原因更坏。
    """
    _save_preference(flag, reason)
    rec = load()
    if rec is None:
        return False
    rec["autoresume"] = bool(flag)
    rec["auto_reason"] = "" if flag else str(reason or "")
    rec["updated"] = round(time.time(), 3)
    path = pending_path()
    fd, tmp = tempfile.mkstemp(prefix=".brc-task-", suffix=".tmp", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rec, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
        return True
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        return False


# ---------------- 判断 ----------------
def config_of(rec):
    """把存档还原成 JobConfig。坏数据返回 None（不抛，开机路径上不能炸）。"""
    try:
        cfg = JobConfig.from_dict(rec.get("config") or {})
    except (TypeError, ValueError):
        return None
    if not cfg.blend or not cfg.output_template or not cfg.frames:
        return None
    return cfg


def progress_of(cfg):
    """读断点文件，返回 {done,total,remaining,complete}；没有断点返回 None。"""
    st = JobState.load(cfg.state_file())
    if st is None:
        return None
    # 断点属于别的任务（换了工程/场景/帧范围）→ 对我们来说等于"还没开始"。
    # 判据与运行时续跑共用一份（state.task_signature），别在这里重写一遍那四个字段。
    if st.signature() != cfg.signature():
        return None
    complete = st.is_complete()
    return {
        "done": st.done_count,
        "total": st.total,
        "failed": len(st.failed),
        "complete": complete,
    }


def check_runnable(cfg, blender_exe, free_fn=None):
    """开机续跑前的体检。返回 (ok, reason) —— 不 ok 时 reason 直接给用户看。"""
    if not os.path.exists(cfg.blend):
        return False, "工程文件不在了：%s" % cfg.blend
    if not blender_exe or not os.path.exists(blender_exe):
        return False, "blender.exe 不在了：%s" % (blender_exe or "(未记录)")
    if "####" not in cfg.output_template:
        return False, "输出模板缺少 #### 占位符：%s" % cfg.output_template
    # 空间不够就别开跑：这条不只是"跑不完"，落在系统盘上还会把 Windows 拖到
    # 进不去桌面（见 diskspace 模块说明）。这里只认 block，warn 不拦开机续跑 ——
    # 那只是"可能写到多少"的估算，不该让一台刚开机的机器什么都不做。
    level, why = diskspace.check(cfg, free_fn=free_fn)
    if level == "block":
        return False, why
    return True, ""


def resume_decision(rec=None):
    """开机时该拿这个存档怎么办。

    返回 (action, reason)：

    - `"run"`    未完成且允许自动续跑 → 直接跑
    - `"prompt"` 未完成但自动续跑被关掉了 → 回填表单，等用户点开始；reason 说明是谁关的
    - `"done"`   已经渲完了 → 清理存档
    - `"drop"`   存档坏了 / 前置条件不满足 → **保留**，等用户把工程/blender 放回去
    """
    rec = rec if rec is not None else load()
    if rec is None:
        return "none", ""
    cfg = config_of(rec)
    if cfg is None:
        return "drop", "存档内容不完整，已忽略"
    blender = rec.get("blender_exe") or ""
    ok, why = check_runnable(cfg, blender)
    if not ok:
        # ⚠️ 这里**不删档**：blender 位置变了、工程被移走了都是可恢复的
        # （用户可能只是插拔了移动硬盘），删了他就再也找不回这次任务了。
        return "drop", why
    prog = progress_of(cfg)
    if prog and prog["complete"]:
        return "done", ""
    if not rec.get("autoresume"):
        return "prompt", (rec.get("auto_reason") or "").strip()
    return "run", ""


def describe(rec):
    """一行话描述存档内容（界面提示用）。"""
    cfg = config_of(rec) if rec else None
    if cfg is None:
        return "（存档无法解析）"
    prog = progress_of(cfg)
    bits = [os.path.basename(cfg.blend) or cfg.blend]
    if cfg.scene:
        bits.append("场景 %s" % cfg.scene)
    bits.append("%d 帧" % len(cfg.frames))
    if prog:
        bits.append("已完成 %d/%d" % (prog["done"], prog["total"]))
    else:
        bits.append("尚未开始")
    return " · ".join(bits)
