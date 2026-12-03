# -*- coding: utf-8 -*-
"""tkinter 界面层。

规则（改这个文件前先看 `guimodel.py`）：
- **业务逻辑一律不在界面里**：表单→配置、事件→状态字段、日志缓冲都在 `guimodel`
- **线程模型**：`RenderJob.run()` 跑在后台线程，它的 `on_event` 只往 `queue.Queue` 里塞；
  主线程用 `root.after` 定时取队列并刷控件。tkinter 不是线程安全的，
  绝不能从工作线程直接改控件。
- **停止**：`job.cancel()`（杀进程树 + 置取消标志），进度已按帧落盘，下次能续跑。

启动：
    python main.py                 # 无位置参数 → 图形界面
    python main.py --demo          # 图形界面 + 自动跑一轮模拟任务（自检/截图用）
"""

import os
import queue
import sys
import threading
import time
import traceback
import tkinter as tk
from tkinter import filedialog, font as tkfont, messagebox, ttk

from . import (applock, autostart, crashlog, diskspace, locate, notify, power,
               queue_store, taskstore, theme)
from . import __version__
from .layout import FROZEN_SUBDIR
from .core import JobConfig, RenderJob
from .guimodel import (AFTERMATH_NOTHING, AFTERMATH_SHUTDOWN, AFTERMATH_SLEEP,
                       DEFAULT_RETRY, DEPTH_KEEP_LABEL, DEVICES, ENGINES, FORMATS,
                       RETRY_CHOICES, SCENE_NEED_READ_LABEL,
                       checks_from_hidden, hidden_from_checks,
                       coerce_depth, depth_choices, depth_value, format_ext_for,
                       format_from_label, format_label, retarget_extension,
                       retry_note,
                       SCENE_PLACEHOLDERS, FormModel, LogModel, NativeLineFilter,
                       ProgressModel,
                       aftermath_plan, event_line, fields_from_detail,
                       frames_preview, guess_state_path,
                       new_segment, normalise_segment,
                       scene_to_config, settle_task_action,
                       state_summary)
from .inspect import (read_blend_info, scene_detail, scene_names,
                      summarize as summarize_blend)

POLL_MS = 80
LOG_MAX_LINES = 4000

# 队列项状态 → 界面文案（与 queue_store.STATUS_* 对应）
QUEUE_STATUS_TEXT = {
    "pending": "待跑",
    "running": "进行中",
    "done": "已完成",
    "failed": "失败",
}
TITLE = "blender-render-console"
#: 标题栏带版本号：用户经常同时装着几个版本，"这是哪个版本"必须能一眼看到。
#: ⚠️ 版本号**只从** `brconsole.__version__` 取，别在这里再写一份字面量。
#: 标题变了就得同步 `applock.focus_window()` 的查找方式（它按前缀兜底，见那里）。
WINDOW_TITLE = "%s %s · 无头渲染控制台" % (TITLE, __version__)

AUTOSTART_FLAG = autostart.AUTOSTART_FLAG

# 「任务结束后」下拉：显示文案 ↔ 实际值（值就是 guimodel.AFTERMATH_*，别再写一份字面量）
AFTERMATH_LABELS = [("什么都不做", AFTERMATH_NOTHING),
                    ("关机（60 秒倒计时，可取消）", AFTERMATH_SHUTDOWN),
                    ("睡眠", AFTERMATH_SLEEP)]
AFTERMATH_BY_LABEL = {label: value for label, value in AFTERMATH_LABELS}


def _stamp():
    return time.strftime("%m-%d %H:%M:%S")


def _fmt_secs(sec):
    """秒数 → 中文时长（v2 状态栏用）。负数/空给"—"。"""
    try:
        sec = int(round(float(sec)))
    except (TypeError, ValueError):
        return "—"
    if sec <= 0:
        return "—"
    if sec >= 3600:
        return "%d 时 %02d 分" % (sec // 3600, (sec % 3600) // 60)
    if sec >= 60:
        return "%d 分 %02d 秒" % (sec // 60, sec % 60)
    return "%d 秒" % sec
    # 带日期：过夜渲染跨天后，"01:23:45"分不清是今天还是昨天
    return time.strftime("%m-%d %H:%M:%S")


def icon_path():
    """app.ico 的位置：源码运行在仓库 `assets/` 下，打包后在 `_brc/assets/` 下。"""
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", None) or os.path.dirname(sys.executable)
        return os.path.join(base, FROZEN_SUBDIR, "assets", "app.ico")
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "assets", "app.ico")


def _apply_icon(root):
    """设窗口/任务栏图标。

    exe 自己的图标由打包时写进 PE 资源，但 **Tk 窗口不会自动继承** —— 不设的话
    任务栏和标题栏会显示 Tk 自带的羽毛图标。用 `default=` 让后续弹出的子窗口也带上。
    图标缺失或格式不对不该影响功能，所以整体吞异常。
    """
    try:
        p = icon_path()
        if os.path.exists(p):
            root.iconbitmap(default=p)
    except Exception:
        pass


def fit_combobox(cb, values=None, extra=1):
    """按字体实测算下拉框的 `-width`（字符数），让最长的选项能完整显示。

    为什么要算：ttk 的 `-width` 单位是**字符数**，而它的"字符宽"取自字体的平均
    字符宽 —— 中文是双宽，所以 `width=22` 装不下「一直重启，直到全部渲完（默认）」
    这种 15 个汉字的文案，下拉框里显示成尾部被硬切的半句、连省略号都没有
    （Tk 的 combobox 不做 ellipsis）。
    按 `Font.measure()` 折算一次，换 DPI / 换字号都不会再截断。
    """
    try:
        f = tkfont.Font(root=cb, font=cb.cget("font") or "TkDefaultFont")
        unit = max(1, f.measure("0"))
        widest = max(f.measure(str(v)) for v in (values or cb.cget("values")))
        cb.configure(width=int(round(widest / float(unit))) + extra)
    except Exception:
        pass                                    # 字号/字体探测失败不该挡住建界面


class App(object):
    """主窗口。"""

    def __init__(self, root, demo=False, cmd_factory=None, preset_blend=None,
                 autostart_mode=False):
        self.root = root
        self.demo = demo
        self.preset_blend = preset_blend
        # ⚠️ 形参叫 autostart_mode 而不是 autostart：本模块 import 了同名模块，
        #    叫 autostart 会在 __init__ 里把模块名遮住
        self.autostart_mode = autostart_mode
        self.cmd_factory = cmd_factory          # 仅 demo/自检时注入假 Blender
        self.form = FormModel()
        self.prog = ProgressModel()
        self.log = LogModel()
        #: 原生输出折叠器（采样进度一秒最多留一条，其余只计数）
        self.native_filter = NativeLineFilter()
        #: 已经提示过多少"被丢弃的日志行"——只报增量，不刷屏
        self._dropped_shown = 0
        self.q = queue.Queue()
        self.job = None
        self.worker = None
        self.stopping = False
        self._inspected_path = None      # 已经读过配置的工程，避免重复读
        self._inspecting = False
        self._scene_info = None          # 最近一次读到的工程配置（含各场景详情）
        self._frame_preview = []         # 帧段列表展开后的帧号（实时回显的副产物）

        root.title(WINDOW_TITLE)   # 与 applock.focus_window 按标题找窗口共用同一句
        # P0-1：tk 的按钮/下拉回调异常默认只打印到 stderr，打包成 --windowed 后
        # stderr 无处可去 —— 用户看到的就是"点了没反应"。这里统一收进日志 + 落盘。
        root.report_callback_exception = self._on_tk_exception
        _apply_icon(root)
        # 两列布局需要更宽：1000 宽时每列只有 480，输入框短到看不清路径。
        # 1100 是实测折中（每列 ~520）；最小 1000 保证两列都还可用。
        root.geometry("1100x900")
        root.minsize(1000, 760)
        self._build(root)
        self._autofill_blender()
        self._sync_autostart_ui()
        self._sync_resume_ui()
        # P-19：启动时就把 queue.json 里的历史项回填进左栏。原先只在
        # 「添加/复制/移除」等操作里刷新 —— 用户打开一看是空的，加一个工程
        # 却变成两个（旧的那项一直都在存档里，只是没显示）。
        # 开机自启模式稍后由 try_autostart_resume 处理，这里只负责显示。
        if getattr(self, "_ui_v2", False):
            self.root.after(0, self._queue_refresh)
        if demo:
            self._setup_demo()
        elif autostart_mode:
            # 开机自启拉起：认领未完成任务（下面的 after 要等控件都建好、布局完再跑）
            self.root.after(200, self.try_autostart_resume)
        elif preset_blend:
            # 命令行直接把工程带进来：填好并自动读一次配置
            self.v_blend.set(preset_blend)
            self.v_output.set(FormModel.complete_output("", preset_blend))
            self.root.after(200, self.on_inspect)
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        # 手填/粘贴 Blender 路径时清掉版本下拉的旧选择 —— 界面不能说谎
        # （下拉还写着"Blender 5.2"，实际跑的是用户刚粘的另一个路径）
        self.v_blender.trace_add("write", self._on_blender_var_changed)
        self.root.after(POLL_MS, self._poll)

    # ---------------- 界面搭建 ----------------
    def _on_tk_exception(self, exc_type, exc, tb):
        """tkinter 回调异常的统一出口（P0-1）。

        默认实现是 `traceback.print_exception(...)` 到 stderr —— 打包成
        `--windowed` 后 stderr 不存在，异常就此人间蒸发。这里改成：
        日志面板写一行 + 落盘 crash 文件，**绝不退出**（一次误点不该关掉整个程序）。
        """
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        path = crashlog.record("tk-callback", text=text)
        try:
            self.log.add("! 界面回调异常（%s: %s）—— 程序继续运行"
                         % (getattr(exc_type, "__name__", "?"), exc))
            if path:
                self.log.add("  崩溃记录：%s" % path)
        except Exception:
            pass
        try:
            traceback.print_exc()
        except Exception:
            pass

    def _build(self, root):
        """界面入口。默认走 v2（新界面），`BRC_UI_LEGACY=1` 回到两列旧界面。

        v2 = design/mockup_v9.html 的实现。旧实现整份保留在 `_build_legacy`，
        业务逻辑（on_start / _launch / _collect_form …）两套共用。
        """
        if os.environ.get("BRC_UI_LEGACY"):
            self._build_legacy(root)
            return
        self._init_vars()
        self._ui_v2 = True
        self._state_text = "断点：无"
        self._queue_pos_text = ""
        from .ui_v2 import build as build_ui_v2
        build_ui_v2(self, root)

    def _init_vars(self):
        """全部界面变量。两条界面实现共用同一批变量名，所以抽出来。"""
        self.v_blend = tk.StringVar()
        self.v_scene = tk.StringVar(value=SCENE_NEED_READ_LABEL)
        self.v_blender = tk.StringVar()
        self.v_output = tk.StringVar()
        # ⚠️ 帧范围没有 v_* 单值（起/止/步长）：它是**段列表**，每段一行控件、
        #    段数会变，用固定的 StringVar 表达不了（见 `_add_segment_row`）。
        self.v_engine = tk.StringVar(value=ENGINES[0][1])
        self.v_samples = tk.StringVar()
        self.v_device = tk.StringVar(value=DEVICES[0][1])
        self.v_w = tk.StringVar()
        self.v_h = tk.StringVar()
        self.v_pct = tk.StringVar()
        self.v_format = tk.StringVar(value=format_label(FORMATS[0][0]))
        # 图片位数：格式是「保持工程设置」时这里显示"随工程"且控件禁用 ——
        # 说了不碰工程，就不该让人以为还能单独改位数
        self.v_depth = tk.StringVar(value=DEPTH_KEEP_LABEL)
        self.v_resume = tk.BooleanVar(value=True)
        # 原生输出**默认开启**（v0.8.1）：它才是排错时真正有用的东西（Python traceback、
        # 着色器编译失败、纹理找不到都只出现在这里）。重复的采样进度行由
        # `NativeLineFilter` 折叠，不会把面板刷爆。
        self.v_native = tk.BooleanVar(value=True)
        # 重试策略**只有一个下拉**（v0.8.4）：选中的次数同时作用于重启与单帧尝试，
        # 选「一直重复」则两者都不限。
        self.v_retry = tk.StringVar(value=DEFAULT_RETRY)
        # 开机自启勾选态**不从记忆读**，而是按注册表实际登记情况回填 ——
        # 界面必须反映"真的会自启吗"，不能显示一个自己记的、可能已经失效的状态
        self.v_autostart = tk.BooleanVar(value=False)
        self.v_auto_resume = tk.BooleanVar(value=True)
        # 「任务结束后」：本次会话的选择，**不入存档**
        self.v_aftermath = tk.StringVar(value=AFTERMATH_LABELS[0][0])
        # Blender 多版本候选（locate 探测结果），供下拉选择；选择即写 v_blender
        self._blender_by_label = {}
        self._blender_candidates = []
        self.v_blender_ver = tk.StringVar()
        # 挂起的善后倒计时（关机/睡眠）：新任务开始时必须撤掉
        self._pending_countdown = None

    def _build_legacy(self, root):
        pad = {"padx": 6, "pady": 4}
        root.columnconfigure(0, weight=1)
        root.rowconfigure(2, weight=1)

        # ---- 任务配置（两列分区）----
        #
        # 为什么改成两列：14 行平铺成"一堵墙"，找东西全靠读文字。现在左边是
        # 「这个工程渲什么」（工程/场景/Blender/输出），右边是「怎么渲」
        # （引擎/设备/格式）；帧范围、挂机选项、集合横跨两列，因为它们是长条形的。
        # 窗口 1000→1100 是为了两列的输入框都不至于太短。
        box = ttk.LabelFrame(root, text="任务")
        box.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))
        box.columnconfigure(0, weight=1, uniform="col")
        box.columnconfigure(1, weight=1, uniform="col")

        left = ttk.Frame(box)
        left.grid(row=0, column=0, sticky="nsew", padx=(8, 14), pady=(4, 2))
        left.columnconfigure(1, weight=1)      # 输入框吃掉左列的多余宽度

        right = ttk.Frame(box)
        right.grid(row=0, column=1, sticky="nsew", padx=(14, 8), pady=(4, 2))
        right.columnconfigure(1, weight=1)

        self.v_blend = tk.StringVar()
        self.v_scene = tk.StringVar(value=SCENE_NEED_READ_LABEL)
        self.v_blender = tk.StringVar()
        self.v_output = tk.StringVar()
        # ⚠️ 帧范围没有 v_* 单值（起/止/步长）：它是**段列表**，每段一行控件、
        #    段数会变，用固定的 StringVar 表达不了（见 `_add_segment_row`）。
        self.v_engine = tk.StringVar(value=ENGINES[0][1])
        self.v_samples = tk.StringVar()
        self.v_device = tk.StringVar(value=DEVICES[0][1])
        self.v_w = tk.StringVar()
        self.v_h = tk.StringVar()
        self.v_pct = tk.StringVar()
        self.v_format = tk.StringVar(value=format_label(FORMATS[0][0]))
        # 图片位数：格式是「保持工程设置」时这里显示"随工程"且控件禁用 ——
        # 说了不碰工程，就不该让人以为还能单独改位数
        self.v_depth = tk.StringVar(value=DEPTH_KEEP_LABEL)
        self.v_resume = tk.BooleanVar(value=True)
        # 原生输出**默认开启**（v0.8.1）：它才是排错时真正有用的东西（Python traceback、
        # 着色器编译失败、纹理找不到都只出现在这里）。重复的采样进度行由
        # `NativeLineFilter` 折叠，不会把面板刷爆。
        self.v_native = tk.BooleanVar(value=True)
        # 重试策略**只有一个下拉**（v0.8.4）：选中的次数同时作用于重启与单帧尝试，
        # 选「一直重复」则两者都不限。原先一个下拉 + 两个数字框 + 两行说明，
        # 那四件东西其实只表达了一件事（见 guimodel.retry_plan）。
        self.v_retry = tk.StringVar(value=DEFAULT_RETRY)
        # 开机自启勾选态**不从记忆读**，而是下面按注册表实际登记情况回填 ——
        # 界面必须反映"真的会自启吗"，不能显示一个自己记的、可能已经失效的状态
        self.v_autostart = tk.BooleanVar(value=False)
        self.v_auto_resume = tk.BooleanVar(value=True)
        # 「任务结束后」：本次会话的选择，**不入存档** —— 每次启动都回到"什么都不做"，
        # 这是更安全的默认（开机自启续跑完一个任务后，机器不该因为上次的旧选择被关掉）
        self.v_aftermath = tk.StringVar(value=AFTERMATH_LABELS[0][0])
        # Blender 多版本候选（locate 探测结果），供下拉选择；选择即写 v_blender
        self._blender_by_label = {}
        self._blender_candidates = []
        self.v_blender_ver = tk.StringVar()
        # 挂起的善后倒计时（关机/睡眠）：{(dialog, cancel)} —— 新任务开始时必须撤掉，
        # 否则"渲完弹 60 秒倒计时 → 用户这期间点开始渲染 → 机器把新渲染关掉"
        self._pending_countdown = None

        pad = {"padx": 6, "pady": 3}

        # ======== 左列：这个工程渲什么 ========
        r = 0
        ttk.Label(left, text="工程 .blend").grid(row=r, column=0, sticky="w", **pad)
        self.ent_blend = ttk.Entry(left, textvariable=self.v_blend)
        self.ent_blend.grid(row=r, column=1, sticky="ew", **pad)
        self.ent_blend.bind("<FocusOut>", lambda _e: self.maybe_inspect())
        ttk.Button(left, text="浏览…", width=9, command=self.pick_blend).grid(
            row=r, column=2, **pad)

        r += 1
        ttk.Label(left, text="场景").grid(row=r, column=0, sticky="w", **pad)
        self.cmb_scene = ttk.Combobox(left, textvariable=self.v_scene, width=22,
                                      state="disabled", values=[SCENE_NEED_READ_LABEL])
        self.cmb_scene.grid(row=r, column=1, sticky="w", **pad)
        self.cmb_scene.bind("<<ComboboxSelected>>", self.on_scene_change)
        self.lbl_scene = ttk.Label(
            left, text="读取工程配置后可用", style="Muted.TLabel")
        self.lbl_scene.grid(row=r, column=2, sticky="w", **pad)

        r += 1
        ttk.Label(left, text="Blender").grid(row=r, column=0, sticky="w", **pad)
        ttk.Entry(left, textvariable=self.v_blender).grid(row=r, column=1,
                                                          sticky="ew", **pad)
        ttk.Button(left, text="自动探测", width=9,
                   command=self.autofill_blender).grid(row=r, column=2, **pad)

        r += 1
        ttk.Label(left, text="输出模板").grid(row=r, column=0, sticky="w", **pad)
        ttk.Entry(left, textvariable=self.v_output).grid(row=r, column=1,
                                                         sticky="ew", **pad)
        ttk.Button(left, text="选择目录", width=9, command=self.pick_output).grid(
            row=r, column=2, **pad)

        # ======== 右列：怎么渲 ========
        rr = 0
        ttk.Label(right, text="引擎 / 采样").grid(row=rr, column=0, sticky="w", **pad)
        g = ttk.Frame(right)
        g.grid(row=rr, column=1, sticky="w")
        ttk.Combobox(g, textvariable=self.v_engine, width=17, state="readonly",
                     values=[v for _, v in ENGINES]).pack(side="left")
        ttk.Label(g, text="采样").pack(side="left", padx=(10, 2))
        ttk.Entry(g, textvariable=self.v_samples, width=7).pack(side="left")
        ttk.Label(g, text="（留空＝保持工程设置）", foreground="#9aa0a6").pack(
            side="left", padx=(6, 0))

        rr += 1
        ttk.Label(right, text="设备 / 分辨率").grid(row=rr, column=0,
                                                    sticky="w", **pad)
        h = ttk.Frame(right)
        h.grid(row=rr, column=1, sticky="w")
        ttk.Combobox(h, textvariable=self.v_device, width=9, state="readonly",
                     values=[v for _, v in DEVICES]).pack(side="left")
        ttk.Label(h, text="宽").pack(side="left", padx=(10, 2))
        ttk.Entry(h, textvariable=self.v_w, width=6).pack(side="left")
        ttk.Label(h, text="高").pack(side="left", padx=(6, 2))
        ttk.Entry(h, textvariable=self.v_h, width=6).pack(side="left")
        ttk.Label(h, text="%").pack(side="left", padx=(10, 2))
        ttk.Entry(h, textvariable=self.v_pct, width=5).pack(side="left")

        rr += 1
        ttk.Label(right, text="格式 / 位数").grid(row=rr, column=0,
                                                  sticky="w", **pad)
        f = ttk.Frame(right)
        f.grid(row=rr, column=1, sticky="w")
        self.cmb_format = ttk.Combobox(f, textvariable=self.v_format, width=20,
                                       state="readonly",
                                       values=[format_label(s[0]) for s in FORMATS])
        self.cmb_format.pack(side="left")
        self.cmb_format.bind("<<ComboboxSelected>>", self._on_format_changed)
        fit_combobox(self.cmb_format)       # 宽度按最长选项实测算，不靠手填字符数
        ttk.Label(f, text="位数").pack(side="left", padx=(12, 2))
        self.cmb_depth = ttk.Combobox(f, textvariable=self.v_depth, width=7,
                                      state="disabled",
                                      values=depth_choices(FORMATS[0][0]))
        self.cmb_depth.pack(side="left")
        fit_combobox(self.cmb_depth)

        # ---- 分隔：上排是"渲什么/怎么渲"，下排是"渲哪几帧" ----
        ttk.Separator(box, orient="horizontal").grid(
            row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(6, 2))

        # ---- 帧范围：**段列表**（一段一行、可增可删、每段自带步长）----
        #
        # 早先这里是「起/止/步长 + 一个 20 字符宽的帧列表输入框」：多段不连续的序列帧
        # 只能挤在那个框里手打，语法没写在界面上、报错还是 Python 原文，
        # 而且框几乎看不见 —— 等于"功能有，但没人用得上"。
        # 现在改成：点「＋ 添加一段」→ 新起一行 → 填这一段的起/止/步长。
        frames_row = ttk.Frame(box)
        frames_row.grid(row=2, column=0, columnspan=2, sticky="ew", padx=8, pady=2)
        frames_row.columnconfigure(1, weight=1)
        ttk.Label(frames_row, text="帧范围").grid(row=0, column=0, sticky="nw", **pad)
        self.seg_box = ttk.Frame(frames_row)
        self.seg_box.grid(row=0, column=1, sticky="ew")
        self.seg_box.columnconfigure(0, weight=1)
        # 段行容器：增删只重建它，不动下面的按钮与回显行
        self.seg_rows = ttk.Frame(self.seg_box)
        self.seg_rows.grid(row=0, column=0, sticky="w")
        self._seg_rows = []
        seg_btns = ttk.Frame(self.seg_box)
        seg_btns.grid(row=1, column=0, sticky="w", pady=(3, 0))
        ttk.Button(seg_btns, text="＋ 添加一段", width=12,
                   command=self.on_add_segment).pack(side="left")
        ttk.Label(seg_btns, text="多段不连续：加一段填一段；每段可单独填步长"
                                 "（如 100-200 每 5 帧）；段之间重复的帧只渲一次",
                  style="Muted.TLabel").pack(side="left", padx=(10, 0))
        # 实时回显：改了任一格就重算 —— 按下开始之前就能看到"到底会渲哪些帧"
        # wraplength 随容器宽度变：段多的时候这行会很长，不折行就会被右边缘裁掉
        self.lbl_frames = ttk.Label(self.seg_box, text="", style="Muted.TLabel",
                                    justify="left")
        self.lbl_frames.grid(row=2, column=0, sticky="w", pady=(3, 0))
        self.seg_box.bind("<Configure>", self._on_seg_box_resize)

        # ---- 分隔：下面是挂机相关 ----
        ttk.Separator(box, orient="horizontal").grid(
            row=3, column=0, columnspan=2, sticky="ew", padx=10, pady=(6, 2))

        # ======== 通栏：挂机选项 ========
        opts_all = ttk.Frame(box)
        opts_all.grid(row=4, column=0, columnspan=2, sticky="ew", padx=8, pady=2)

        # 第一行：断点续跑 + 失败重试 + 一句说明（窗口 1100 宽，三者放得下）
        opts = ttk.Frame(opts_all)
        opts.grid(row=0, column=0, sticky="w")
        ttk.Checkbutton(opts, text="从断点续跑（未完成的帧接着渲染）",
                        variable=self.v_resume).pack(side="left")
        # 重试策略只剩这一个下拉（v0.8.4）：**选中的次数同时管重启和单帧尝试**。
        # 原先的「连续无进展」「单帧最多尝试」两个数字框 + 两行长说明表达的是同一件事，
        # 全删了（见 guimodel.retry_plan）。
        ttk.Label(opts, text="失败重试").pack(side="left", padx=(16, 6))
        self.cmb_retry = ttk.Combobox(opts, textvariable=self.v_retry, state="readonly",
                                      values=list(RETRY_CHOICES))
        self.cmb_retry.pack(side="left")
        fit_combobox(self.cmb_retry, list(RETRY_CHOICES))
        self.cmb_retry.bind("<<ComboboxSelected>>", lambda _e: self._sync_retry_note())
        # 说明跟着下拉走：它是"这一次到底放宽/收紧了什么"，不含它就等于没解释
        self.lbl_retry_note = ttk.Label(opts, text=retry_note(DEFAULT_RETRY),
                                        style="Muted.TLabel")
        self.lbl_retry_note.pack(side="left", padx=(10, 0))

        opts2 = ttk.Frame(opts_all)
        opts2.grid(row=1, column=0, sticky="w", pady=(2, 0))
        ttk.Checkbutton(opts2, text="显示 Blender 原生输出（默认开，同类进度行自动折叠）",
                        variable=self.v_native).pack(side="left")

        # ---- 开机自启 / 自动续跑 ----
        boot = ttk.Frame(opts_all)
        boot.grid(row=2, column=0, sticky="w", pady=(2, 0))
        self.chk_autostart = ttk.Checkbutton(
            boot, text="开机自动启动", variable=self.v_autostart,
            command=self.on_toggle_autostart)
        self.chk_autostart.pack(side="left")
        # ⚠️ 这个勾选**必须真的接上**：曾经它只是个摆设（v_auto_resume 建了、显示了，
        #    全项目没有一处读它 —— 勾/取消都没作用）。现在它有两个作用点：
        #    ① 点「开始渲染」时按勾选态写存档里的 autoresume；
        #    ② 当场改已有存档的标记（取消勾选立刻生效，不用等下次开始）。
        self.chk_auto_resume = ttk.Checkbutton(
            boot, text="启动时自动续跑未完成任务", variable=self.v_auto_resume,
            command=self.on_toggle_auto_resume)
        self.chk_auto_resume.pack(side="left", padx=(12, 0))
        self.lbl_autostart = ttk.Label(boot, text="", style="Muted.TLabel")
        self.lbl_autostart.pack(side="left", padx=10)

        misc = ttk.Frame(opts_all)
        misc.grid(row=3, column=0, sticky="w", pady=(2, 0))
        ttk.Label(misc, text="任务结束后").pack(side="left")
        self.cmb_aftermath = ttk.Combobox(misc, textvariable=self.v_aftermath, width=15,
                                          state="readonly",
                                          values=[l for l, _ in AFTERMATH_LABELS])
        self.cmb_aftermath.pack(side="left", padx=(4, 0))
        ttk.Label(misc, text="Blender 版本").pack(side="left", padx=(18, 2))
        self.cmb_blender_ver = ttk.Combobox(misc, textvariable=self.v_blender_ver,
                                            width=20, state="readonly", values=[])
        self.cmb_blender_ver.pack(side="left")
        self.cmb_blender_ver.bind("<<ComboboxSelected>>", self.on_blender_version)
        ttk.Label(misc, text="（探测到多个版本时可切换）",
                  style="Muted.TLabel").pack(side="left", padx=(6, 0))

        # ---- 分隔：下面是场景级配置 ----
        ttk.Separator(box, orient="horizontal").grid(
            row=5, column=0, columnspan=2, sticky="ew", padx=10, pady=(6, 2))

        # ---- 集合显示（v0.10.0 的隐藏集合）----
        #
        # 勾选＝渲染时**显示**，取消勾选＝渲染时隐藏。底层存的是 hidden 列表，
        # 语义相反，只在界面边界用 hidden_from_checks/checks_from_hidden 转一次
        # （别去反转存储结构：断点签名与 driver 都按 hidden 解释它）。
        # 位置：跟着场景走 —— 集合本来就是场景级的，放挂机选项下面没有道理。
        coll_row = ttk.Frame(box)
        coll_row.grid(row=6, column=0, columnspan=2, sticky="ew", padx=8, pady=2)
        coll_row.columnconfigure(1, weight=1)
        ttk.Label(coll_row, text="集合显示").grid(row=0, column=0, sticky="nw", **pad)
        self.collections_box = ttk.Frame(coll_row)
        self.collections_box.grid(row=0, column=1, sticky="ew")
        self.collections_hint = ttk.Label(
            self.collections_box, text="读取工程配置后出现；勾选＝渲染时显示",
            style="Muted.TLabel")
        self.collections_hint.pack(anchor="w")
        self._collection_vars = {}       # 集合名 -> BooleanVar（True＝显示）

        info = ttk.Frame(box)
        info.grid(row=7, column=0, columnspan=2, sticky="ew", padx=8, pady=(2, 6))
        self.btn_inspect = ttk.Button(info, text="读取工程配置", width=14,
                                      command=self.on_inspect)
        self.btn_inspect.pack(side="left")
        self.lbl_inspect = ttk.Label(info, text="选好工程后会自动读一次（引擎/采样/"
                                                "分辨率/帧范围/输出路径）",
                                     style="Muted.TLabel")
        self.lbl_inspect.pack(side="left", padx=10)

        # ---- 控制条 ----
        bar = ttk.Frame(root)
        bar.grid(row=1, column=0, sticky="ew", padx=8, pady=4)
        self.btn_start = ttk.Button(bar, text="开始渲染", style="Accent.TButton",
                                    command=self.on_start)
        self.btn_start.pack(side="left")
        self.btn_stop = ttk.Button(bar, text="停止", command=self.on_stop,
                                   state="disabled")
        self.btn_stop.pack(side="left", padx=6)
        ttk.Button(bar, text="打开输出目录", command=self.open_output_dir).pack(side="left")
        # 渲染中**禁用**：中途删断点，内存态要到下一帧完成才补写，这个窗口期里
        # 崩溃会把已完成帧的进度全部丢掉
        self.btn_clear_state = ttk.Button(bar, text="清空断点",
                                          command=self.clear_state)
        self.btn_clear_state.pack(side="left", padx=6)
        ttk.Button(bar, text="清空日志", command=self.clear_log).pack(side="left")
        # 队列是 v0.10.0 的能力，0.9.1 的单页布局里没有它的位置 —— 先做成独立窗口，
        # 等布局定稿再决定是收进主窗口还是留成工具窗，逻辑不用重写。
        self.btn_queue = ttk.Button(bar, text="渲染队列…", command=self.open_queue)
        self.btn_queue.pack(side="left", padx=(6, 0))
        self.lbl_state = ttk.Label(bar, text="", style="Muted.TLabel")
        self.lbl_state.pack(side="right")

        # ---- 进度 ----
        prog = ttk.LabelFrame(root, text="进度")
        prog.grid(row=2, column=0, sticky="nsew", padx=8, pady=4)
        prog.columnconfigure(0, weight=1)
        prog.rowconfigure(2, weight=1)

        self.pb = ttk.Progressbar(prog, orient="horizontal", mode="determinate",
                                  maximum=100)
        self.pb.grid(row=0, column=0, columnspan=2, sticky="ew", padx=6, pady=(6, 2))
        # 状态与 ETA **合成一行**（曾经 ETA 是右侧另贴的一个右对齐 Label：
        # 它没有权重、宽度随文字变，长起来会往左顶、和状态文字叠在一起 —— 界面会错乱）。
        # 现在只有这一个 Label，整行 left 对齐，`_refresh` 把两段文字拼起来塞进去。
        self.lbl_status = ttk.Label(prog, text="就绪", anchor="w", justify="left")
        self.lbl_status.grid(row=1, column=0, columnspan=2, sticky="ew", padx=6)

        # ⚠️ `wrap="none"` 会让长行（Windows 路径动辄上百字符）**直接被右边缘裁掉**，
        #    而这里只有竖向滚动条，横着看不到 —— 出错时最关键的那行往往就是被裁的那行。
        #    `wrap="word"` 实测两件事都做到了：中文/英文按词换行；单个超长 token（路径）
        #    也会在控件边界处断开（`tmp_probe/probe_wrap.py` 对照过三种模式）。
        self.txt = tk.Text(prog, height=12, wrap="word", state="disabled",
                           font=("Consolas", 9), relief="flat",
                           **theme.log_widget_colors())
        self.vs = ttk.Scrollbar(prog, orient="vertical", command=self.txt.yview)
        self._sb_style = theme.SCROLL_STYLE
        self.txt.configure(yscrollcommand=self._on_log_scroll)
        self.txt.grid(row=2, column=0, sticky="nsew", padx=(6, 0), pady=6)
        self.vs.grid(row=2, column=1, sticky="ns", pady=6)

        # ---- 底部说明 ----
        ttk.Label(root, text="渲染走 `blender -b` 无头模式，不改动你的 .blend；"
                             "崩溃或停止后再次开始即可从断点继续。",
                  style="Muted.TLabel").grid(row=3, column=0, sticky="w",
                                             padx=10, pady=(0, 8))

        # 段行的初始值取自 `FormModel` 的默认（**唯一来源**，别在这里再写一份 "1"/"250"）
        self._set_segments(self.form.segments)

    # ---------------- 帧段（多段不连续的序列帧） ----------------
    def _add_segment_row(self, seg, focus=False):
        """建一行「段 N · 起 / 止 / 步长 · ✕」。返回这一行的句柄（存在 `_seg_rows`）。"""
        seg = normalise_segment(seg)
        row = ttk.Frame(self.seg_rows)
        row.grid(row=0, column=0, sticky="w")      # 真正的位置由 _sync_segment_ui 重排
        handle = {"row": row, "label": ttk.Label(row, text="段 %d" % (len(self._seg_rows) + 1),
                                                 width=5),
                  "vars": {}, "entries": {}, "btn_remove": None}
        handle["label"].pack(side="left")
        for key, caption, width in (("start", "起", 7), ("end", "止", 7),
                                    ("step", "步长", 4)):
            ttk.Label(row, text=caption).pack(side="left", padx=(6, 2))
            var = tk.StringVar(value=seg.get(key, ""))
            ent = ttk.Entry(row, textvariable=var, width=width)
            ent.pack(side="left")
            var.trace_add("write", lambda *_a: self._refresh_frame_preview())
            handle["vars"][key] = var
            handle["entries"][key] = ent
        btn = ttk.Button(row, text="✕", width=2,
                         command=lambda: self.on_remove_segment(handle))
        btn.pack(side="left", padx=(8, 0))
        handle["btn_remove"] = btn
        self._seg_rows.append(handle)
        if focus:
            handle["entries"]["start"].focus_set()
        return handle

    def _set_segments(self, segments):
        """用一份段列表**重建**界面上的段行（增删 / 存档回填 / 读工程配置都走它）。

        为什么是重建而不是逐行同步：段数是会变的，逐个改控件又要处理"多了少了"，
        容易留下没接线的控件。这里一次拆光重建，配合 `_sync_segment_ui` 重排编号。
        """
        for h in self._seg_rows:
            h["row"].destroy()
        self._seg_rows = []
        for seg in (list(segments) or [new_segment()]):
            self._add_segment_row(seg)
        self._sync_segment_ui()

    def _sync_segment_ui(self):
        """重排段号与**位置** + 只剩一段时禁掉「✕」（任务至少要有一段）+ 刷新回显。

        ⚠️ 位置必须在这里重排，不能在 `_add_segment_row` 里用 `len(self._seg_rows)` 当行号：
        删掉中间一段后，列表长度与"已被占用的网格行"就对不上了 —— 再添加一段会**落在
        同一格里，两行重叠，界面上少一行**（实测抓到：段 1、段 2、段 3 里显示出的只有
        段 1 和段 3，而模型里三段都在）。位置这件事只由这里说了算。
        """
        only_one = len(self._seg_rows) <= 1
        for i, h in enumerate(self._seg_rows):
            h["row"].grid(row=i, column=0, sticky="w", pady=1)
            h["label"].configure(text="段 %d" % (i + 1))
            h["btn_remove"].configure(state="disabled" if only_one else "normal")
        self._refresh_frame_preview()

    def _read_segments(self):
        return [{k: v.get() for k, v in h["vars"].items()} for h in self._seg_rows]

    def _default_output_for(self, blend):
        """v2 默认输出目录：工程目录\\output\\2026_12_03\\工程名_####。

        按天归档不覆盖前一天；带工程名，同一天多工程不冲突。
        用户仍可手改；手改后再点「读取配置」会被重算（那是主动刷新）。
        """
        if not blend:
            return ""
        base = os.path.dirname(os.path.abspath(blend))
        name = os.path.splitext(os.path.basename(blend))[0]
        day = time.strftime("%Y_%m_%d")
        return os.path.join(base, "output", day, name + "_####")

    def _refresh_frame_preview(self):
        """实时回显：改任一格就重算 —— 合法绿字「共 N 帧：…」，不合法红字指出第几段。"""
        frames, text, ok = frames_preview(self._read_segments())
        self._frame_preview = frames
        self.lbl_frames.configure(text=text, style="OK.TLabel" if ok else "Warn.TLabel")

    def _on_seg_box_resize(self, event):
        """帧范围那块变宽/变窄 → 跟着调回显的折行宽度，保证它永远不被右边缘裁掉。

        只设 `wraplength`（idempotent），不去改父容器尺寸，所以不会和布局互相触发。
        """
        self.lbl_frames.configure(wraplength=max(320, event.width - 8))

    def on_add_segment(self):
        """「＋ 添加一段」：新起一行并把光标放进去 —— 加完直接输。"""
        self._add_segment_row(new_segment(), focus=True)
        self._sync_segment_ui()
        self._log("新增第 %d 段帧范围 —— 填「起」（只渲一帧就只填起帧，"
                  "要区间就把「止」也填上）" % len(self._seg_rows))

    def on_remove_segment(self, handle):
        if len(self._seg_rows) <= 1:
            return                       # 只剩一段时按钮是禁用的，这里再兜一道
        handle["row"].destroy()
        self._seg_rows.remove(handle)
        self._sync_segment_ui()
        self._log("已移除 1 段帧范围，现在 %d 段" % len(self._seg_rows))

    # ---------------- 表单动作 ----------------
    def _autofill_blender(self):
        try:
            cands = locate.find_blender()
        except Exception:
            cands = []
        self._blender_candidates = list(cands)
        self._sync_blender_versions()
        if cands:
            self.v_blender.set(cands[0])
            if len(cands) > 1:
                self._log("检测到多个 Blender，使用 %s（其余：%s）"
                          % (cands[0], ", ".join(cands[1:3])))

    def _sync_blender_versions(self):
        """把 locate 的候选列表灌进版本下拉（显示父目录名，重名退回全路径）。"""
        self._blender_by_label = {}
        labels = []
        for p in self._blender_candidates:
            parent = os.path.basename(os.path.dirname(p))
            label = parent if parent else p
            if label in self._blender_by_label:      # 同名父目录 → 用全路径区分
                label = p
            self._blender_by_label[label] = p
            labels.append(label)
        self.cmb_blender_ver.configure(values=labels)
        if labels:
            self.v_blender_ver.set(labels[0])
        else:
            self.v_blender_ver.set("")

    def on_blender_version(self, _event=None):
        """版本下拉选择 → 写入 Blender 路径（与手填等价，后续渲染用哪份一目了然）。"""
        path = self._blender_by_label.get(self.v_blender_ver.get())
        if path and path != self.v_blender.get():
            self.v_blender.set(path)
            self._log("Blender 改为：%s" % path)

    def _on_blender_var_changed(self, *args):
        """v_blender 变化时校准版本下拉（双向）：路径等于某候选 → 选中它；
        对不上（手填别的路径）→ 清空。下拉与输入框必须说的是同一件事，
        否则界面在说谎（下拉写着"Blender 5.2"，实际跑的是刚粘的另一个路径）。
        """
        target = os.path.normcase(self.v_blender.get())
        match = next((l for l, p in self._blender_by_label.items()
                      if os.path.normcase(p) == target), None)
        if self.v_blender_ver.get() != (match or ""):
            self.v_blender_ver.set(match or "")

    def autofill_blender(self):
        old = self.v_blender.get()
        self._autofill_blender()
        if not self.v_blender.get():
            messagebox.showwarning("没找到 Blender",
                                   "自动扫描没找到 blender.exe，请手动指定路径。")
        elif old and old != self.v_blender.get():
            self._log("Blender 改为：%s" % self.v_blender.get())

    def pick_blend(self):
        path = filedialog.askopenfilename(
            title="选择 .blend 工程",
            filetypes=[("Blender 工程", "*.blend"), ("所有文件", "*.*")])
        if path:
            self.v_blend.set(path)
            if not self.v_output.get():
                self.v_output.set(FormModel.complete_output("", path))
            self.on_inspect()             # 选完立刻把工程里的渲染配置读出来

    def maybe_inspect(self):
        """手填/粘贴路径后失焦时也试着读一次（同一个工程不重复读）。"""
        p = self.v_blend.get().strip()
        if p and os.path.exists(p) and p != self._inspected_path:
            self.on_inspect()

    # ---------------- 读取工程里的渲染配置 ----------------
    def on_inspect(self):
        if self._inspecting or self.prog.running:
            return                        # 渲染中别去抢 Blender
        blend = self.v_blend.get().strip()
        if not blend or not os.path.exists(blend):
            messagebox.showwarning("还没选工程", "先选一个 .blend 工程文件。")
            return
        blender = self.v_blender.get().strip()
        if not blender or not os.path.exists(blender):
            self._autofill_blender()
            blender = self.v_blender.get().strip()
        if not blender or not os.path.exists(blender):
            messagebox.showwarning("缺少 Blender 路径",
                                   "读取工程配置需要先指定 blender.exe。")
            return

        self._inspecting = True
        self._inspected_path = blend
        # 换工程了：旧工程的场景列表立刻作废，读完再填（否则会拿旧场景名去渲染）
        self._scene_info = None
        self._reset_scene_combo()
        self.btn_inspect.configure(state="disabled")
        self.lbl_inspect.configure(text="正在读取工程配置…", style="Muted.TLabel")
        self.log.add("读取工程配置：%s（一次会把工程里所有场景都读出来）"
                     % os.path.basename(blend))
        threading.Thread(target=self._inspect_worker, args=(blender, blend),
                         daemon=True).start()

    def _inspect_worker(self, blender, blend):
        try:
            info = read_blend_info(blender, blend, timeout=300)
        except Exception as e:
            info = {"ok": False, "error": "%s: %s" % (type(e).__name__, e)}
        self.q.put(("__inspect__", info))

    def _apply_inspect(self, info):
        self._inspecting = False
        self.btn_inspect.configure(state="normal")
        if not info or not info.get("ok"):
            msg = (info or {}).get("error", "未知错误")
            self.lbl_inspect.configure(text="读取失败（可手填下面的参数）",
                                       style="Muted.TLabel")
            self.log.add("! 读取工程配置失败：%s" % msg.replace("\n", " "))
            self._scene_info = None
            self._reset_scene_combo()
            return

        self._scene_info = info
        names = scene_names(info)
        active = info.get("scene") or ""
        if getattr(self, "_ui_v2", False):
            self.lbl_current.configure(
                text=os.path.basename(info.get("blend") or "") or "未选择工程")
        # 顶层字段就是「激活场景」那一份，直接拿来填表单
        self._fill_from_detail(info, active)
        # v2：读取完成后把真实参数写回队列快照。⚠️ 必须放在 _fill_from_detail
        # **之后** —— 曾经放在前面，_collect_form 收集的是还没填充的旧表单，
        # to_config 直接报错，队列快照永远是占位的「1 帧」（P-11）
        if getattr(self, "_ui_v2", False):
            cid = getattr(self, "_queue_current_id", None)
            if cid:
                self._collect_form()
                cfg, errors, _warns = self.form.to_config()
                if not errors:
                    queue_store.update_config(
                        cid, cfg, (self.v_blender.get() or "").strip())
                self._queue_refresh()

        res = info.get("resolution") or [0, 0]
        self.lbl_inspect.configure(
            text="已读取：%s · 场景 %s · %sx%s · 采样 %s · 帧 %s-%s" % (
                info.get("engine"), active, res[0], res[1],
                "-" if info.get("samples") is None else info.get("samples"),
                info.get("frame_start"), info.get("frame_end")),
            style="OK.TLabel")
        self.log.add("已读取工程配置：" + summarize_blend(info))
        self._update_scene_combo(names, active)
        self._report_scene_camera(info, active)

    def _fill_from_detail(self, detail, name=""):
        """按一个场景的配置重填表单（引擎/采样/分辨率/输出路径、帧范围都是 per-scene 的）。

        帧范围只填**第 1 段**、其余段原样留着：用户自己加的那几段是他明确要渲的片断，
        读一次工程配置就全抹掉等于把他的输入吃了。而第 1 段本来就是"工程自己的帧范围"。
        """
        fields = fields_from_detail(detail, self.v_blend.get().strip())
        # v2 默认输出：不取工程里设的路径，按「工程目录\output\当日日期\工程名_####」生成
        # —— 每天渲的自动归档，不覆盖前一天；带工程名，同一天多工程不冲突
        if getattr(self, "_ui_v2", False):
            fields["output"] = self._default_output_for(
                fields.get("blend") or self.v_blend.get().strip())
        segs = self._read_segments() or [new_segment()]
        for key in ("start", "end", "step"):
            if key in fields:
                segs[0][key] = str(fields[key])
        self._set_segments(segs)
        for key, var in (("engine", self.v_engine),
                         ("samples", self.v_samples), ("device", self.v_device),
                         ("width", self.v_w), ("height", self.v_h),
                         ("pct", self.v_pct),
                         ("output", self.v_output)):
            if key in fields:
                var.set(fields[key])
        # 格式走显示文案（下拉里是"保持工程设置"这种中文，不是裸 identifier）
        if "file_format" in fields:
            self.v_format.set(format_label(fields["file_format"]))
        # 格式定下来之后位数下拉才有候选；工程里读到的位数交给它回填
        self._sync_depth_ui(format_from_label(self.v_format.get()),
                            fields.get("color_depth"))
        # 集合清单只存在于顶层 info（inspect 只列**激活场景**的集合），
        # scene_detail 里没有 —— 所以切场景时 detail.get 是 None，保留原样不误清。
        if detail.get("collections") is not None:
            # P-17：重读**同一工程**时必须保留用户手选的隐藏集合。原先无条件用
            # 工程里 hide_render 的现状重建勾选区 —— 用户取消了某个勾选，再点一次
            # 「读取配置」就把选择抹回全勾选，hidden_collections 跟着变回 []，
            # 表现就是"集合功能没反应"。首读时还没有控件，自然用工程现状。
            keep = None
            if self._collection_vars:
                same_blend = (os.path.abspath(self.v_blend.get().strip())
                              == os.path.abspath((detail.get("blend") or "").strip()))
                if same_blend:
                    keep = self._hidden_collections()
            self._set_collections(detail.get("collections") or (), preferred_hidden=keep)
        return fields

    def _set_collections(self, collections, preferred_hidden=None):
        """按工程里读到的集合清单重建勾选区。勾选＝渲染时显示。

        `collections` 是 inspect 给的结构：[{"name","objects","hidden"}, ...]，
        `hidden` 是工程里 hide_render 的现状（True＝本来就不渲）。
        界面语义与它相反，用 checks_from_hidden 转一次。

        `preferred_hidden` 非空时优先用它（用户手选 / 队列快照），否则才用工程现状。
        """
        for w in self.collections_box.winfo_children():
            w.destroy()
        self._collection_vars = {}
        items = [c for c in (collections or []) if c.get("name")]
        if not items:
            self.collections_hint = ttk.Label(
                self.collections_box, text="这个工程里没有可隐藏的集合",
                style="Muted.TLabel")
            self.collections_hint.pack(anchor="w")
            return
        names = [c["name"] for c in items]
        if preferred_hidden is None:
            already_hidden = [c["name"] for c in items if c.get("hidden")]
        else:
            already_hidden = [n for n in (preferred_hidden or ()) if n in names]
        shown = set(checks_from_hidden(names, already_hidden))
        grid = ttk.Frame(self.collections_box)
        grid.pack(anchor="w", fill="x")
        for i, c in enumerate(items):
            name = c["name"]
            var = tk.BooleanVar(value=name in shown)
            text = name if not c.get("objects") else "%s (%d)" % (name, c["objects"])
            # 窗口放宽到 1100 之后每行能站 8 个勾选框（原先是 4 个）
            ttk.Checkbutton(grid, text=text, variable=var,
                            command=self._on_collection_check).grid(
                row=i // 8, column=i % 8, sticky="w", padx=(0, 12), pady=1)
            self._collection_vars[name] = var
        self.collections_hint = ttk.Label(
            self.collections_box, text="", style="Muted.TLabel")
        self.collections_hint.pack(anchor="w", pady=(3, 0))
        self._update_collection_hint()

    def _on_collection_check(self):
        """用户改了勾选 → 立刻回显"已隐藏 N 个"，别等到渲染才知道设没设上。"""
        self._update_collection_hint()

    def _update_collection_hint(self):
        """集合区下方那行提示：把当前隐藏了几个、是哪几个说清楚。"""
        hint = getattr(self, "collections_hint", None)
        if hint is None:
            return
        hidden = self._hidden_collections()
        total = len(self._collection_vars)
        if hidden:
            text = ("共 %d 个集合 · 本次隐藏 %d 个：%s（不改 .blend）"
                    % (total, len(hidden), "、".join(hidden)))
        else:
            text = ("共 %d 个集合 · 全部参与渲染；取消勾选＝渲染时隐藏（不改 .blend）"
                    % total)
        try:
            hint.configure(text=text)
        except Exception:
            pass

    def _hidden_collections(self):
        """界面勾选态 → 要隐藏的集合名列表（交给 FormModel）。"""
        if not self._collection_vars:
            return []
        names = list(self._collection_vars)
        checked = [n for n, v in self._collection_vars.items() if v.get()]
        return hidden_from_checks(names, checked)

    def _apply_form_model(self, fm):
        """把一份 FormModel 铺到界面上（切队列项 / 跑队列前用）。

        与 `_fill_from_detail` 的分工：那个是「从 .blend 读到的值」填表单，
        这个是「从队列快照里的 JobConfig」填表单 —— 后者是用户当时改过的值，
        优先级更高，所以不复用读取那套补全规则。
        """
        self.v_blend.set(fm.blend or "")
        self.v_blender.set(fm.blender or "")
        self.v_output.set(fm.output or "")
        self.v_scene.set(fm.scene or SCENE_NEED_READ_LABEL)
        self._set_segments([dict(s) for s in (fm.segments or [new_segment()])])
        self.v_engine.set(fm.engine or ENGINES[0][1])
        self.v_samples.set(fm.samples or "")
        self.v_device.set(fm.device or DEVICES[0][1])
        self.v_w.set(fm.width or "")
        self.v_h.set(fm.height or "")
        self.v_pct.set(fm.pct or "")
        self.v_format.set(format_label(fm.file_format or FORMATS[0][0]))
        self._sync_depth_ui(format_from_label(self.v_format.get()),
                            fm.color_depth)
        self.v_resume.set(bool(fm.resume))
        self.v_retry.set(fm.retry or DEFAULT_RETRY)
        self.lbl_retry_note.configure(text=retry_note(self.v_retry.get()))
        # 集合：FormModel 存 hidden 列表，界面要反成勾选态
        if self._collection_vars:
            shown = set(checks_from_hidden(list(self._collection_vars),
                                           fm.hidden_collections))
            for name, var in self._collection_vars.items():
                var.set(name in shown)
        self._refresh_state_label()

    # ---------------- 渲染队列（v0.10.0 的能力） ----------------
    def open_queue(self):
        """打开渲染队列窗口。单例：已经开着就提到前面。"""
        win = getattr(self, "_queue_win", None)
        if win is not None and win.winfo_exists():
            win.refresh()
            win.lift()
            win.focus_force()
            return
        self._queue_win = QueuePanel(self)

    def add_current_to_queue(self):
        """把当前表单的快照加入队列。配置不完整就拒绝，不存半成品快照。"""
        self._collect_form()
        cfg, errors, warns = self.form.to_config()
        for w in warns:
            self._log("! %s" % w)
        if errors:
            messagebox.showerror("配置有问题", "\n".join("· " + e for e in errors))
            return None
        # 注意 add() 返回的是 (队列 dict, 新项)，不是单项本身
        q, item = queue_store.add(cfg, (self.form.blender or "").strip())
        self._log("已加入队列：%s（队列共 %d 项）"
                  % (os.path.basename(cfg.blend), len(q.get("items") or [])))
        return item

    def apply_queue_item(self, item):
        """把某个队列项的快照铺回表单（用户检查 / 手工改 / 跑之前）。"""
        fm = FormModel.from_config(item.get("config") or {},
                                   item.get("blender_exe") or "")
        self._apply_form_model(fm)
        # 快照不是"刚从 .blend 读到的配置"，别拿上一个工程的 info 去下判断
        self._inspected_path = None
        self._log("已载入队列项：%s" % os.path.basename(fm.blend or "（空）"))

    # ---------------- v2 队列：左栏列表 ----------------
    QUEUE_STATUS_TEXT = {"pending": "待跑", "running": "渲染中",
                         "done": "完成", "failed": "失败"}

    def queue_add_project(self):
        """v2 添加工程：选文件 → 立即入队 → 异步读取 → 回填快照。

        不等读取完才入队（大工程要 9 秒，用户会以为卡了）——
        先用最小快照占位，读取完成后 `update_config` 修正。
        """
        path = filedialog.askopenfilename(
            title="选择 Blender 工程",
            filetypes=[("Blender 工程", "*.blend"), ("所有文件", "*.*")],
            parent=self.root)
        if not path:
            return
        self.v_blend.set(path)
        try:
            cfg = JobConfig(blend=path, frames=[1],
                            output_template=FormModel.complete_output("", path))
        except Exception as e:
            self._log("! 无法入队：%s" % e)
            return
        q, item = queue_store.add(cfg, (self.v_blender.get() or "").strip())
        self._queue_current_id = item["id"]
        self._log("已加入队列：%s（正在读取配置…）" % os.path.basename(path))
        self._queue_refresh()
        self.on_inspect()            # 读取完成后 _apply_inspect 会 update_config

    def _selected_queue_item(self):
        sel = self.qtree.selection() if getattr(self, "qtree", None) else ()
        if not sel:
            return None
        q = queue_store.load() or {}
        return next((i for i in (q.get("items") or [])
                     if i.get("id") == sel[0]), None)

    def queue_tree_selected(self):
        item = self._selected_queue_item()
        if item:
            self.apply_queue_item(item)

    def queue_copy(self):
        """复制选中项：id 换新、状态归 pending，插到原位置后面。"""
        item = self._selected_queue_item()
        if not item:
            return
        q = queue_store.load() or {}
        items = q.get("items") or []
        idx = next((i for i, it in enumerate(items)
                    if it.get("id") == item["id"]), None)
        if idx is None:
            return
        new = dict(item)
        new["id"] = "%d-%s" % (int(time.time() * 1000),
                               os.path.basename((item.get("config") or {})
                                                .get("blend") or "copy"))
        new["status"] = "pending"
        items.insert(idx + 1, new)
        queue_store.save(items, q.get("current", 0))
        self._log("已复制 1 项：%s" % os.path.basename(new["id"]))
        self._queue_refresh()

    def queue_remove(self):
        item = self._selected_queue_item()
        if item and queue_store.remove(item["id"]):
            self._log("已移除：%s" % os.path.basename(
                (item.get("config") or {}).get("blend") or ""))
            self._queue_refresh()

    def queue_move(self, delta):
        item = self._selected_queue_item()
        if item and queue_store.move(item["id"], delta):
            self._queue_refresh()
            if self.qtree.exists(item["id"]):
                self.qtree.selection_set(item["id"])

    def _refresh_queue_tree(self):
        """左栏 Treeview 从 queue.json 读最新状态。"""
        if not getattr(self, "qtree", None):
            return
        keep = self.qtree.selection()
        for iid in self.qtree.get_children():
            self.qtree.delete(iid)
        total = 0
        items = (queue_store.load() or {}).get("items") or []
        for i, item in enumerate(items, 1):
            cfg = item.get("config") or {}
            name = os.path.splitext(os.path.basename(cfg.get("blend") or ""))[0] or "（空）"
            n = len(cfg.get("frames") or [])
            total += n
            status = item.get("status") or "pending"
            self.qtree.insert("", "end", iid=item.get("id"),
                              values=(name, "%d 帧" % n if n else "—",
                                      self.QUEUE_STATUS_TEXT.get(status, status)))
        if keep and self.qtree.exists(keep):
            self.qtree.selection_set(keep)
        running = bool(getattr(self, "_queue_active", False))
        self.lbl_queue_count.configure(
            text="%d 项 · 共 %d 帧%s" % (len(items), total,
                                         "　·　队列正在跑" if running else ""))

    def run_queue(self, panel=None):
        """按队列顺序逐项渲染。每项用自己的快照与断点。"""
        if self.prog.running:
            messagebox.showinfo("正在渲染", "当前任务还没跑完，先等它结束或点「停止」。")
            return
        # v2：用户手改了选中项的参数 → 先写回快照再跑，否则改动会被旧快照覆盖（P-13）
        if getattr(self, "_ui_v2", False):
            item = self._selected_queue_item()
            if item:
                self._collect_form()
                cfg, errors, _w = self.form.to_config()
                if not errors:
                    queue_store.update_config(
                        item["id"], cfg, (self.v_blender.get() or "").strip())
        q = queue_store.load() or {}
        items = [i for i in (q.get("items") or []) if i.get("status") != "done"]
        if not items:
            messagebox.showinfo("队列是空的", "先「＋ 添加工程」，再来跑。")
            return
        self._queue_plan = list(items)
        self._queue_pos = 0
        self._queue_active = True
        self._queue_win = panel or getattr(self, "_queue_win", None)
        self._queue_pos_text = "队列第 1/%d 项" % len(items)
        self._log("队列开始：共 %d 项，按顺序逐项渲染" % len(items))
        self._run_next_queue_item()

    def _run_next_queue_item(self):
        if not getattr(self, "_queue_active", False):
            return
        plan = getattr(self, "_queue_plan", [])
        if self._queue_pos >= len(plan):
            self._queue_active = False
            self._queue_pos_text = ""
            self._log("队列全部跑完")
            self._queue_refresh()
            return
        item = plan[self._queue_pos]
        self._queue_pos += 1
        self._queue_current_id = item.get("id")
        self._queue_pos_text = "队列第 %d/%d 项" % (self._queue_pos, len(plan))
        self.apply_queue_item(item)
        queue_store.set_status(item["id"], "running")
        self._queue_refresh()
        # silent=True：队列里某一项配置坏了不能弹框卡住整条队列
        if not self.on_start(silent=True):
            queue_store.set_status(item["id"], "failed")
            self._log("! 这一项没跑起来，跳过它继续下一项")
            self._queue_refresh()
            # P-18：推进链上任何一步抛异常都不能让队列静默停在这里。
            # 用钩子包一层，异常写日志后照样推进下一项。
            self.root.after(200, self._queue_step)

    def _queue_finished(self, kind):
        """一项跑完：写状态，再推进下一项。只在队列模式下动作。"""
        if not getattr(self, "_queue_active", False):
            return
        # P-18：这段在 `_handle` 里跑，整体异常虽被 `_poll` 兜住，但那样
        # `after(400)` 就不会注册 —— 队列静默停在已完成这一项。所以这里自己兜，
        # 保证"标记状态 + 排下一步"无论前面出什么事都一定发生。
        try:
            item_id = getattr(self, "_queue_current_id", None)
            if item_id:
                queue_store.set_status(item_id,
                                       "done" if kind == "job_done" else "failed")
            self._queue_refresh()
        except Exception as e:
            self._ui_error("队列单项收尾", e)
        finally:
            self.root.after(400, self._queue_step)

    def _queue_step(self):
        """队列推进的统一钩子：单步异常留痕，队列继续往下走。"""
        try:
            self._run_next_queue_item()
        except Exception as e:
            self._ui_error("推进渲染队列", e)
            # 失败这一步已经标记 running，这里纠正为 failed，别让它永远挂着
            cid = getattr(self, "_queue_current_id", None)
            if cid:
                try:
                    queue_store.set_status(cid, "failed")
                except Exception:
                    pass
            self.root.after(200, self._queue_step)

    def _queue_refresh(self):
        if getattr(self, "_ui_v2", False):
            self._refresh_queue_tree()
            return
        win = getattr(self, "_queue_win", None)
        if win is not None and win.winfo_exists():
            win.refresh()

    def _update_scene_combo(self, names, active):
        """场景下拉：只有一个场景时只显示名字，多个时可切换。"""
        if not names:
            self._reset_scene_combo()
            return
        self.cmb_scene.configure(values=names, state="readonly")
        # 场景名长度由工程决定（"Scene.001" 还算短，中文场景名能到十几个字），
        # 写死 width=26 会被截、ttk 的下拉也不做省略号 —— 按字体实测重算
        fit_combobox(self.cmb_scene, names)
        self.v_scene.set(active if active in names else names[0])
        if len(names) == 1:
            self.lbl_scene.configure(text="工程里只有这一个场景", style="Muted.TLabel")
        else:
            self.lbl_scene.configure(
                text="工程有 %d 个场景，可切换（切换后参数按该场景重填）" % len(names),
                style="OK.TLabel")
            self.log.add("注意：工程里有 %d 个场景：%s。当前用「%s」（Blender 里激活的那个），"
                         "可在「场景」里切换。" % (len(names), "、".join(names), active))

    def _reset_scene_combo(self):
        self.cmb_scene.configure(values=[SCENE_NEED_READ_LABEL], state="disabled")
        self.v_scene.set(SCENE_NEED_READ_LABEL)
        self.lbl_scene.configure(text="读取工程配置后可用；工程里只有一个场景时不用管它",
                                 style="Muted.TLabel")

    def _report_scene_camera(self, detail, name):
        """没有相机的场景 Blender 会直接拒绝渲染 —— 早点说，别等按下开始才报错。"""
        if detail and not detail.get("camera"):
            self.log.add("! 场景「%s」没有设置相机，渲染这个场景会失败（在 Blender 里给它指定相机）"
                         % name)

    def on_scene_change(self, _event=None):
        """切换场景：按该场景的配置重填表单（不用再起一次 Blender）。"""
        name = self.v_scene.get()
        if name in SCENE_PLACEHOLDERS:
            return
        info = self._scene_info or {}
        if os.path.abspath(info.get("blend") or "") != os.path.abspath(self.v_blend.get().strip()):
            self.log.add("! 换过工程了，请点「读取工程配置」重新读一次再切换场景")
            return
        detail = scene_detail(info, name)
        if detail is None:
            self.log.add("! 读到的配置里没有场景「%s」，请点「读取工程配置」重新读一次" % name)
            return

        self._fill_from_detail(detail, name)
        res = detail.get("resolution") or [0, 0]
        self.lbl_inspect.configure(
            text="场景 %s：%s · %sx%s · 采样 %s · 帧 %s-%s" % (
                name, detail.get("engine"), res[0], res[1],
                "-" if detail.get("samples") is None else detail.get("samples"),
                detail.get("frame_start"), detail.get("frame_end")),
            style="OK.TLabel")
        self.log.add("已切换到场景 %s（引擎 %s · %sx%s · 帧 %s-%s）"
                     % (name, detail.get("engine"), res[0], res[1],
                        detail.get("frame_start"), detail.get("frame_end")))
        self._report_scene_camera(detail, name)

    def pick_output(self):
        d = filedialog.askdirectory(title="选择输出目录")
        if d:
            self.v_output.set(os.path.join(d, "frame_####"))

    def open_output_dir(self):
        if not self.v_output.get().strip():
            messagebox.showinfo("还没填输出模板", "先填输出模板（或选个 .blend 自动补全）。",
                                parent=self.root)
            return
        d = os.path.dirname(os.path.abspath(self.v_output.get()))
        if os.path.isdir(d):
            try:
                os.startfile(d)                 # Windows
            except Exception as e:
                self._log("打不开目录：%r" % (e,))
        else:
            messagebox.showinfo("目录还不存在", "输出目录还没创建：%s" % d)

    def clear_state(self):
        if self.prog.running:
            messagebox.showinfo("渲染进行中",
                                "正在渲染，断点由任务自己维护。\n要清空请先停止任务。",
                                parent=self.root)
            return
        p = guess_state_path(self.v_output.get())
        if os.path.exists(p):
            try:
                os.remove(p)
                self._log("已清空断点：%s" % p)
            except OSError as e:
                messagebox.showerror("删除失败", str(e))
        else:
            self._log("没有断点文件（%s）" % p)
        self._refresh_state_label()

    def clear_log(self):
        self.log.clear()
        self._dropped_shown = 0          # 清空后重新记账（log.clear 已把 dropped 归零）
        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.configure(state="disabled")

    def _on_log_scroll(self, first, last):
        """日志滚动条的"看得见/看不见"切换（Text 的 `yscrollcommand` 回调）。

        内容装得下时 ttk 会把滑块拉满整条槽 —— 一条 10px 的亮灰长条就会常驻在日志右边，
        跟正文抢注意力。这里按可见范围在两套**杆宽一致**的样式之间切：
        装得下 → `Flat.`（滑块与槽同色，等于看不见）；溢出了 → 正常样式（滑块回来）。

        ⚠️ 不能改成"把滚动条控件藏起来"：一藏日志就宽出 10px，`wrap="word"` 立刻重新
        折行，行数一变又会反过来改变"要不要藏"的判定 —— 会来回闪。换样式不动布局。
        """
        self.vs.set(first, last)
        idle = float(first) <= 0.0 and float(last) >= 1.0
        want = theme.SCROLL_FLAT_STYLE if idle else theme.SCROLL_STYLE
        if want != self._sb_style:
            self._sb_style = want
            self.vs.configure(style=want)

    # ---------------- 启动 / 停止 ----------------
    # ---------------- 开机自启 / 任务存档 ----------------
    def _sync_autostart_ui(self):
        """对齐注册表真实情况，并同步到程序设置窗口（若开着）。"""
        self._sync_autostart_ui_inner()
        lbl = getattr(self, "_settings_autostart_label", None)
        if lbl is not None and lbl.winfo_exists():
            lbl.configure(text=self.lbl_autostart.cget("text"))

    def _sync_autostart_ui_inner(self):
        """把勾选态对齐到**注册表的真实情况**（而不是程序自己记的状态）。"""
        if not autostart.supported():
            self.v_autostart.set(False)
            self.chk_autostart.configure(state="disabled")
            self.lbl_autostart.configure(text="（当前系统不支持开机自启）")
            return
        cmd = autostart.registered_command()
        self.v_autostart.set(bool(cmd))
        if not cmd:
            self.lbl_autostart.configure(text="")
        elif autostart.is_current():
            self.lbl_autostart.configure(text="已登记：%s" % cmd)
        else:
            # 换过目录/换过解释器：开机拉起的是**另一个**程序，必须让用户看见
            self.lbl_autostart.configure(
                text="⚠ 登记的是别的位置：%s（重新勾一次即刷新）" % cmd)

    def on_toggle_autostart(self):
        want = bool(self.v_autostart.get())
        ok, msg = autostart.sync(want)
        if not ok:
            # 注册表没改成功 → 勾选必须回滚，否则界面在撒谎
            self.v_autostart.set(not want)
            messagebox.showerror("开机自启设置失败", msg, parent=self.root)
            return
        self._log(msg)
        self._sync_autostart_ui()

    def on_toggle_auto_resume(self):
        """「启动时自动续跑未完成任务」——不只是个偏好，还当场改存档里的标记。

        为什么要当场改：用户取消勾选时的意思就是"别自己跑"。等到下次点开始才生效的话，
        这段时间里机器一崩，开机还是会自动跑起来 —— 与他的意思相反。
        """
        want = bool(self.v_auto_resume.get())
        if taskstore.load() is None:
            # 别悄悄吞掉 —— 勾了没反应，用户会以为坏了
            self._log("当前没有待办任务：这个开关会在下次点「开始渲染」时写入存档")
            return
        if taskstore.set_autoresume(
                want, "" if want else "你在界面上取消了「启动时自动续跑未完成任务」"):
            self._log("已%s开机自动续跑未完成任务（断点不受影响）"
                      % ("开启" if want else "取消"))

    def _sync_resume_ui(self):
        """勾选态对齐到**存档的真实情况**（而不是程序自己记的默认值）。"""
        rec = taskstore.load()
        if rec is not None:
            self.v_auto_resume.set(bool(rec.get("autoresume", True)))

    # ---- 输出格式 / 图片位数 ----
    def _depth_value(self):
        """位数下拉的当前实际取值（"随工程" → 空串）。"""
        return depth_value(self.v_depth.get())

    def _sync_depth_ui(self, fmt, depth=None):
        """按格式刷新位数下拉的候选与取值，返回 `(实际位数, 是否被改过)`。

        候选来自 `guimodel.depth_choices()`（同一张实测表），**不在这里再写一份**
        "哪个格式认几位"—— 两张表一定会漂（AGENTS 坑 31/44）。
        格式是「保持工程设置」时控件禁用：没有可选的位数，也不该让人以为能单独改。
        """
        fmt = str(fmt or "").strip().upper()
        old = self._depth_value() if depth is None else str(depth or "").strip()
        values = depth_choices(fmt)
        self.cmb_depth.configure(values=values)
        fit_combobox(self.cmb_depth, values=values)    # 候选变长（如 16 位）时别被截尾
        if not fmt:
            self.cmb_depth.configure(state="disabled")
            self.v_depth.set(DEPTH_KEEP_LABEL)
            return "", bool(old)
        self.cmb_depth.configure(state="readonly")
        d, changed = coerce_depth(fmt, old)
        self.v_depth.set(d)
        return d, changed

    def _on_format_changed(self, _event=None):
        """切格式：位数收敛到白名单 + 输出模板的扩展名跟着改。"""
        fmt = format_from_label(self.v_format.get())
        depth, changed = self._sync_depth_ui(fmt)
        tpl = self.v_output.get().strip()
        if tpl:
            new_tpl = retarget_extension(tpl, fmt)
            if new_tpl != tpl:
                self.v_output.set(new_tpl)
                self.log.add("输出模板的扩展名跟着格式改成 .%s"
                             "（不改的话会写出一个扩展名名不副实的文件）"
                             % format_ext_for(fmt))
        if changed:
            if fmt:
                self.log.add("位数已改成 %s 位：%s 只支持 %s"
                             % (depth, fmt, " / ".join(depth_choices(fmt))))
            else:
                self.log.add("格式回到「保持工程设置」，位数也一并交还给工程（不覆盖）")

    # ---- 失败重试（一个下拉） ----
    def _sync_retry_note(self):
        """切下拉时**只改旁边那句说明**，不动别的控件。

        三个重试参数（重启次数 / 单帧尝试 / 无进展兜底）已经由选中的次数在
        `guimodel.retry_plan()` 里一次算出，所以没有"切选项时要同步另一个框"这回事 ——
        那正是原来那套（下拉 + 两个数字框）最招人烦的地方。
        """
        self.lbl_retry_note.configure(text=retry_note(self.v_retry.get()))

    def _apply_form_model(self, fm):
        """把 `FormModel` 铺到控件上（开机续跑回填用）。"""
        self.form = fm
        self.v_blend.set(fm.blend)
        self.v_blender.set(fm.blender)
        self.v_output.set(fm.output)
        self._set_segments(fm.segments)
        self.v_engine.set(fm.engine)
        self.v_samples.set(fm.samples)
        self.v_device.set(fm.device)
        self.v_w.set(fm.width)
        self.v_h.set(fm.height)
        self.v_pct.set(fm.pct)
        self.v_format.set(format_label(fm.file_format))
        self._sync_depth_ui(format_from_label(self.v_format.get()), fm.color_depth)
        self.v_scene.set(fm.scene)
        self.v_resume.set(fm.resume)
        # 存档里的次数已经由 `FormModel.from_config` 变成下拉文案，这里贴上去 + 刷新说明。
        # 预设里没有的次数（老存档里的"7 次"）要临时补进候选，否则 readonly 的下拉
        # 显示不出这个值、看起来像"回填丢了"。
        label = fm.retry
        values = list(RETRY_CHOICES)
        if label not in values:
            values.append(label)
        self.cmb_retry.configure(values=values)
        fit_combobox(self.cmb_retry, values)
        self.v_retry.set(label)
        self._sync_retry_note()

    def _save_task(self, cfg, blender):
        """点击开始后**先存档再跑**：只有这样，进程被强杀时才有东西可供开机续跑。"""
        auto = bool(self.v_auto_resume.get())
        try:
            p = taskstore.save(cfg, blender, autoresume=auto,
                               reason="你在界面上关掉了「启动时自动续跑未完成任务」")
            self._log("任务已存档：%s（%s）"
                      % (p, "意外中断后开机可自动续跑" if auto
                         else "已按你的设置关掉自动续跑，中断后需手动点开始"))
        except Exception as e:
            # 存不上只损失"自动续跑"，不该拦住建档本身，但必须在日志里说清楚
            self._log("! 任务存档失败（不影响本次渲染，但开机不会自动续跑）：%s: %s"
                      % (type(e).__name__, e))

    def try_autostart_resume(self):
        """开机自启拉起时的入口：认领未完成任务。

        ⚠️ 整段包一层 try —— 这是**无人值守**路径（由 `root.after` 拉起），
        而打包成窗口版后 stderr 无处可去：一旦这里抛异常，用户看到的就是
        "设了开机自启、开完机什么都没发生"，一个字的线索都没有。
        出错时至少要留下日志，并把存档**原样留着**（下次还能认领）。
        """
        try:
            self._adopt_pending()
        except Exception as e:
            self._log("! 认领未完成任务时出错：%s: %s" % (type(e).__name__, e))
            self._log("  待办存档保留在 %s，修好后重开即可继续" % taskstore.pending_path())

    def _adopt_pending(self):
        rec = taskstore.load()
        if rec is None:
            self._log("开机自启：没有未完成任务，正常启动")
            return
        action, why = taskstore.resume_decision(rec)
        if action == "none":
            return
        if action == "done":
            self._log("上次的任务已经渲完（%s），清理待办存档" % taskstore.describe(rec))
            taskstore.clear()
            return
        if action == "drop":
            # ⚠️ 不删档：工程/blender 挪了位置都是可恢复的，删了就找不回这次任务
            self._log("! 有待办任务但暂时跑不了：%s" % why)
            self._log("  存档保留在 %s，恢复后重开即可继续" % taskstore.pending_path())
            return

        self._apply_form_model(FormModel.from_config(rec.get("config") or {},
                                                     rec.get("blender_exe") or ""))
        if action == "prompt":
            self._log("检测到未完成任务：%s" % taskstore.describe(rec))
            # 原因本身可能带括号（"上次运行没能跑完（有帧一直失败）"），所以别再套一层括号
            self._log("  不自动跑 —— %s；确认参数后点「开始渲染」接着跑"
                      % (why or "自动续跑已关闭"))
            return
        self._log("检测到未完成任务，自动续跑：%s" % taskstore.describe(rec))
        self.root.after(300, self.on_start)

    def _collect_form(self):
        self.form.blend = self.v_blend.get()
        self.form.scene = self.v_scene.get()
        self.form.blender = self.v_blender.get()
        self.form.output = self.v_output.get()
        self.form.segments = self._read_segments()
        self.form.engine = self.v_engine.get()
        self.form.samples = self.v_samples.get()
        self.form.device = self.v_device.get()
        self.form.width = self.v_w.get()
        self.form.height = self.v_h.get()
        self.form.pct = self.v_pct.get()
        self.form.file_format = format_from_label(self.v_format.get())
        self.form.color_depth = self._depth_value()
        self.form.resume = self.v_resume.get()
        self.form.retry = self.v_retry.get()
        # 集合勾选态 → 要隐藏的集合名。界面勾选＝显示，所以没勾的才是 hidden，
        # 转换只在 _hidden_collections() 里做一次（别在这里再写反一遍）。
        self.form.hidden_collections = self._hidden_collections()
        # 「显示原生输出」只是界面偏好，不进 JobConfig（`FormModel.show_native` 已删除：
        # 它当年存进来之后全项目没有一处读它 —— AGENTS 坑 35 的同款）

    def on_start(self, silent=False):
        """`silent` 供队列使用：配置有问题时不弹框，只记一行日志并返回 False。

        弹框在批处理里是个陷阱——夜里跑队列，某一项路径没了就卡在对话框上，
        后面所有项都不动。所以队列逐项跑时一律走 silent。
        """
        self._collect_form()
        cfg, errors, warns = self.form.to_config()
        for w in warns:
            self._log("! %s" % w)
        if errors:
            if silent:
                self._log("! 跳过这一项：%s" % "；".join(errors))
            else:
                messagebox.showerror("配置有问题", "\n".join("· " + e for e in errors))
            return False
        blender = (self.form.blender or "").strip()
        if not blender:
            if silent:
                self._log("! 跳过这一项：没指定 blender.exe")
            else:
                messagebox.showerror("配置有问题",
                                     "还没指定 blender.exe（点「自动探测」或手填）")
            return False
        if not os.path.exists(blender):
            if silent:
                self._log("! 跳过这一项：blender.exe 不存在：%s" % blender)
            else:
                messagebox.showerror("配置有问题", "blender.exe 不存在：%s" % blender)
            return False

        bad = self._scene_conflict()
        if bad:
            if silent:
                self._log("! 跳过这一项：%s" % bad.replace("\n", " "))
            else:
                messagebox.showerror("配置有问题", bad)
            return False

        # 空间预检要放在**存档之前**：拦下来的任务不该留下待办存档，
        # 否则下次开机它会以 drop 态被认领一次，白跑一趟提示。
        level, why = diskspace.check(cfg)
        if level == "block":
            if silent:
                self._log("! 跳过这一项：磁盘空间不足")
            else:
                messagebox.showerror("磁盘空间不足，先别开始", why)
            return False
        if level == "warn":
            for line in why.splitlines():
                self._log("! %s" % line)

        return self._launch(cfg, blender)

    def _launch(self, cfg, blender):
        """真正启动一次渲染：撤倒计时 → 存档 → 建 job → 起线程。成功返回 True。"""
        # 撤掉挂起的关机/睡眠倒计时 —— 但**要等所有校验都过了**再撤：
        # 配置错误（缺 blender、场景冲突、空间不足）根本没开始新任务，
        # 却把用户刚设的关机撤掉，等于让机器白开一夜（P-W6）。
        self._cancel_pending_countdown()
        # P0-2：默认把原生输出落一份文件。界面日志只存在内存（上限 4000 行，
        # 超出删一半），进程退出即消失 —— 挂机几小时出问题时无从回溯。
        # 放在输出目录的 `_logs/` 下（不与图片混在一起），按天一个文件、追加写；
        # 跨天续跑仍写回存档里带的那个路径，保证同一任务一个文件。
        self._ensure_log_path(cfg)
        # 存档要**赶在起线程之前**：晚一步就意味着"已经开始跑但还没存档"这段窗口里
        # 被强杀会让这次任务无从续起
        self._save_task(cfg, blender)
        # 防睡眠守卫在这里注入（组合根职责）：CLI 与 GUI 都长跑，谁构造谁注入
        self.job = RenderJob(cfg, blender, cmd_factory=self.cmd_factory,
                             power_guard=(power.keep_awake, power.allow_sleep))
        self.stopping = False
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        # 模型必须在这里就复位：`job_start` 事件要等后台线程跑起来才到（中间还有
        # 建目录、读/写断点这些磁盘 IO），而 `_refresh` 每 80ms 就用模型刷一次界面 ——
        # 不复位的话，进度条会先跳回上一轮的百分比再归零，状态栏也会闪一下旧文案。
        self.prog.reset()
        self.pb["value"] = 0
        self._refresh()
        # 这次从哪个断点开始，开始前就说清楚（否则"看着像从零开始"）
        self._refresh_state_label()
        self.btn_clear_state.configure(state="disabled")
        self.worker = threading.Thread(target=self._worker, daemon=True)
        self.worker.start()
        # 把"哪几段、共几帧"写进日志：过夜挂机时回头查日志，得能一眼看出这次渲的是什么
        self._log("开始渲染：%s%s（%d 段，%d 帧 —— %s）"
                  % (cfg.blend, "（场景 %s）" % cfg.scene if cfg.scene else "",
                     len(self.form.segments), len(cfg.frames),
                     self.lbl_frames.cget("text")))
        # P-17：集合设置必须**在开始时**就说清楚。原先只有 driver 回读成功
        # 才有人 emit collections_hidden，hidden 为空时整条日志一个字都没有 ——
        # 用户根本不知道自己勾的那几个到底有没有下发（坑 35 的同款）。
        hidden_now = list(getattr(cfg, "hidden_collections", None) or [])
        if hidden_now:
            self._log("集合显示：本次隐藏 %s（其余渲染；只内存生效，不改 .blend）"
                      % "、".join(hidden_now))
        elif self._collection_vars:
            self._log("集合显示：全部 %d 个集合参与渲染（未设置隐藏）"
                      % len(self._collection_vars))
        return True

    def _ensure_log_path(self, cfg):
        """给没指定日志路径的任务补一个默认落盘位置（P0-2）。

        失败一律静默 —— 日志落不了盘不该拦住渲染（那才是本末倒置）。
        """
        if getattr(cfg, "log_path", None):
            return
        try:
            out_dir = os.path.dirname(os.path.abspath(cfg.output_template))
            log_dir = os.path.join(out_dir, "_logs")
            os.makedirs(log_dir, exist_ok=True)
            cfg.log_path = os.path.join(
                log_dir, "render_%s.log" % time.strftime("%Y%m%d"))
        except OSError:
            cfg.log_path = None

    def _scene_conflict(self):
        """选了场景、但该工程里没这个名字 → 拦下来。

        为什么要在界面拦：命令行 `-S 不存在的场景` 时 Blender **只打一行英文提示就
        照常渲染默认场景、退出码还是 0**（实测 5.2.2），不拦就会静默渲出一整套错图。
        """
        scene = scene_to_config(self.v_scene.get())
        info = self._scene_info
        if not scene or not info:
            return ""
        if os.path.abspath(info.get("blend") or "") != os.path.abspath(self.v_blend.get().strip()):
            return ""                      # 配置是上一个工程读的，别拿它下判断
        names = scene_names(info)
        if names and scene not in names:
            return ("工程里没有场景「%s」。\n\n现有场景：%s\n\n"
                    "点「读取工程配置」刷新一遍再选。" % (scene, "、".join(names)))
        return ""

    def _worker(self):
        """后台线程：只负责跑任务，事件一律入队。"""
        try:
            self.job.run(on_event=lambda kind, ev: self.q.put((kind, ev)))
        except Exception as e:                   # 兜底：core 本身不抛，但别把线程打死
            self.q.put(("job_error", {"error": "%s: %s" % (type(e).__name__, e)}))

    def on_stop(self):
        if self.job is None or self.stopping:
            return
        self.stopping = True
        self.job.cancel()
        self.btn_stop.configure(state="disabled")
        self._log("正在停止…（已完成的部分已保存，下次可从断点继续）")
        # 主动停止 = "我知道，别自己跑"：撤掉自动续跑标记，但断点文件原样留着。
        # 改标记而不是删存档 —— 删了断点就成了"没跑过"，用户还得从头来。
        if taskstore.set_autoresume(False, "你点了「停止」"):
            self._log("已取消开机自动续跑（断点保留，想继续随时点「开始渲染」）")
        # 队列模式：停止 = 暂停整条队列。当前项状态退回 pending（断点保留，
        # 点「跑队列」会从这一项接着跑），不记 failed —— 是你主动停的。
        if getattr(self, "_queue_active", False):
            self._queue_active = False
            cid = getattr(self, "_queue_current_id", None)
            if cid:
                queue_store.set_status(cid, "pending")
            self._queue_refresh()
            self._log("队列已暂停：当前项断点已保留，点「跑队列」从这一项接着跑")

    # ---------------- 程序设置窗口（v2，L6）----------------
    def open_program_settings(self):
        """⚙ 程序设置：低频项收纳在这里（Blender/自启/结束后/原生输出）。

        行业标准位置 —— Media Encoder 的 Preferences、Deadline 的 Options。
        0.11 的错误是把「失败重试」这种每次可能调的也塞进去；这次只放低频项。

        控件每次打开时新建（绑定共享变量），关闭即销毁 —— tkinter 控件
        不能换 parent，变量是双向绑定的，所以状态天然同步。
        """
        win = getattr(self, "_settings_win", None)
        if win is not None and win.winfo_exists():
            win.deiconify()
            win.lift()
            win.focus_force()
            return
        win = tk.Toplevel(self.root)
        self._settings_win = win
        win.title("程序设置 — blender-render-console %s" % __version__)
        win.transient(self.root)
        win.configure(bg=theme.PANEL)
        win.resizable(False, False)
        # 不做模态（grab_set）：渲染中用户需要回主界面看日志，锁住等于把人挡在外面

        body = tk.Frame(win, bg=theme.PANEL)
        body.pack(fill="both", expand=True, padx=14, pady=12)

        def section(title):
            ttk.Label(body, text=title).pack(anchor="w", pady=(10, 2))
            tk.Frame(body, bg=theme.BORDER, height=1).pack(fill="x", pady=(0, 6))

        def row():
            f = tk.Frame(body, bg=theme.PANEL)
            f.pack(fill="x", pady=3)
            return f

        # ---- Blender ----
        section("Blender")
        r = row()
        ttk.Label(r, text="程序路径", width=10).pack(side="left")
        ttk.Entry(r, textvariable=self.v_blender).pack(
            side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(r, text="自动探测", width=9,
                   command=self.autofill_blender).pack(side="left")
        r = row()
        ttk.Label(r, text="版本", width=10).pack(side="left")
        cmb = ttk.Combobox(r, textvariable=self.v_blender_ver, width=26,
                           state="readonly",
                           values=self.cmb_blender_ver.cget("values"))
        cmb.pack(side="left")
        cmb.bind("<<ComboboxSelected>>", lambda _e: self.on_blender_version())
        ttk.Label(r, text="探测到多个版本时可切换", style="Muted.TLabel").pack(
            side="left", padx=(8, 0))

        # ---- 启动 ----
        section("启动")
        r = row()
        self._settings_chk_autostart = ttk.Checkbutton(
            r, text="开机自动启动（写入注册表 Run 项）",
            variable=self.v_autostart, command=self.on_toggle_autostart)
        self._settings_chk_autostart.pack(side="left")
        self._settings_autostart_label = ttk.Label(
            r, text=self.lbl_autostart.cget("text"), style="Muted.TLabel")
        self._settings_autostart_label.pack(side="left", padx=(10, 0))
        r = row()
        ttk.Checkbutton(r, text="启动时自动续跑未完成任务",
                        variable=self.v_auto_resume,
                        command=self.on_toggle_auto_resume).pack(side="left")

        # ---- 渲染结束后 ----
        section("渲染结束后")
        r = row()
        ttk.Label(r, text="任务结束后", width=10).pack(side="left")
        ttk.Combobox(r, textvariable=self.v_aftermath, width=16,
                     state="readonly",
                     values=[l for l, _ in AFTERMATH_LABELS]).pack(
            side="left", padx=(0, 0))
        ttk.Label(r, text="只有全部渲完才触发；主动取消或失败绝不动作",
                  style="Muted.TLabel").pack(side="left", padx=(10, 0))

        # ---- 日志与输出 ----
        section("日志与输出")
        r = row()
        ttk.Checkbutton(r, text="显示 Blender 原生输出（排错用，同类进度行自动折叠）",
                        variable=self.v_native).pack(side="left")

        # ---- 关于 ----
        section("关于")
        ttk.Label(body, text="本程序版本：%s　·　界面：v2（2026-12-03 重构）"
                  % __version__).pack(anchor="w")
        ttk.Label(body, text="Blender 版本：以「Blender」组的下拉与路径为准（支持多版本切换）",
                  style="Muted.TLabel").pack(anchor="w", pady=(2, 0))
        ttk.Label(body, text="无头渲染（blender -b），不改动 .blend 文件",
                  style="Muted.TLabel").pack(anchor="w", pady=(2, 0))

        btns = tk.Frame(win, bg=theme.PANEL)
        btns.pack(fill="x", padx=14, pady=(0, 12))
        ttk.Button(btns, text="关闭", width=10, command=win.destroy).pack(
            side="right")

        # 打开时同步一次自启状态（注册表 → 勾选 + 提示文字）
        self._sync_autostart_ui()

        # 居中于主窗口上方
        win.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width()
                                   - win.winfo_width()) // 2
        y = self.root.winfo_y() + 80
        win.geometry("+%d+%d" % (max(0, x), max(0, y)))

    def on_close(self):
        if self.job is not None and self.prog.running:
            if not messagebox.askokcancel("任务还在跑", "停止并退出？进度已保存。",
                                          parent=self.root):
                return
            self.job.cancel()
            # 关窗退出等同于「主动停止」：撤掉自动续跑，别下次开机偷跑
            taskstore.set_autoresume(False, "你在渲染过程中关掉了窗口")
            if self.worker and self.worker.is_alive():
                self.worker.join(timeout=5)
        self.root.destroy()

    # ---------------- 事件循环 ----------------
    def _poll(self):
        """UI 心跳。⚠️ `after` 必须无条件续上（P-16）。

        曾经这里只有一个 try/except queue.Empty：任何一次 `_handle` / `_flush_log`
        / `_refresh` 抛异常，整个轮询就永久停掉 —— 渲染线程照跑（图照样出、断点照样写），
        但日志、进度条、状态栏冻结在异常那一刻。用户看到的就是"日志自己断开了、
        渲染中日志没输出"，而磁盘上 97 帧早渲完了。所以：
        - 每个事件单独兜异常：一个坏事件不能挡住后面的事件；
        - 三段工作各自兜异常：日志写不进去也不能拖垮状态栏；
        - `after` 放进 finally：不管发生什么，心跳都得跳下去。
        """
        try:
            try:
                while True:
                    kind, ev = self.q.get_nowait()
                    try:
                        self._handle(kind, ev)
                    except Exception as e:
                        self._ui_error("处理事件 %s" % kind, e)
            except queue.Empty:
                pass
            try:
                self._flush_log()
            except Exception as e:
                self._ui_error("刷新日志", e)
            try:
                self._refresh()
            except Exception as e:
                self._ui_error("刷新状态", e)
        finally:
            self.root.after(POLL_MS, self._poll)

    def _ui_error(self, where, exc):
        """心跳里的异常留痕：写进日志，但绝不再抛、也不打断轮询。

        同类异常 30 秒内只报一次 —— 坏事件可能每 80ms 来一条，刷屏会把真正的
        错误信息冲走（和 NativeLineFilter 折叠采样行是同一个道理）。
        """
        sig = "%s|%s: %s" % (where, type(exc).__name__, exc)
        now = time.time()
        if (sig == getattr(self, "_ui_error_last", None)
                and now - getattr(self, "_ui_error_at", 0) < 30):
            return
        self._ui_error_last, self._ui_error_at = sig, now
        try:
            self.log.add("! 界面异常（%s）：%s: %s —— 渲染不受影响，界面继续刷新"
                         % (where, type(exc).__name__, exc))
        except Exception:
            pass
        try:
            import traceback
            traceback.print_exc()
        except Exception:
            pass

    def _handle(self, kind, ev):
        if kind == "__inspect__":        # 后台读工程配置的结果，不进 ProgressModel
            self._apply_inspect(ev)
            return
        if kind == "job_start":
            self.native_filter.reset()   # 新任务重新记账，别把上一轮的折叠数带过来
        self.prog.on_event(kind, ev)
        if kind == "native":
            if self.v_native.get() and ev.get("line"):
                # 默认开启 + 折叠：采样进度一秒最多留一条，被折掉的数量会附在下一条前面
                for text in self.native_filter.feed(ev["line"]):
                    self.log.add("  | %s" % text)
            elif ev.get("phase"):
                self.log.add("  · %s" % ev["phase"])
            return
        line = event_line(kind, ev)
        if line:
            self.log.add(line)
        if kind in ("job_done", "job_error"):
            # 任务收尾：把最后一段的折叠数交代清楚，否则尾部那截等于被静默吞掉
            for text in self.native_filter.flush():
                self.log.add("  | %s" % text)
            self.btn_start.configure(state="normal")
            self.btn_stop.configure(state="disabled")
            self.btn_clear_state.configure(state="normal")
            self.worker = None
            self._refresh_state_label()
            self._settle_task(kind, ev)
            self._finish_notify(kind, ev)
            # 队列模式下单项结束**不判关机/睡眠**：一个中途失败就把机器关掉太危险，
            # 而且队列里还有下一项。整条队列跑完也不自动关机（要关请手动设一次）。
            if not getattr(self, "_queue_active", False):
                self._maybe_aftermath(kind, ev)
            self._queue_finished(kind)

    def _settle_task(self, kind, ev):
        """一轮跑完后处置待办存档。判据在 `guimodel.settle_task_action`（可单测）。"""
        action, reason = settle_task_action(kind, ev)
        if action == "clear":
            if taskstore.clear():
                self._log("全部帧渲完，已清理待办存档（下次开机不会再自动跑）")
        elif taskstore.set_autoresume(False, reason):
            self._log("已撤掉开机自动续跑（原因：%s；断点保留，修好后点「开始渲染」接着跑）"
                      % reason)
        self._sync_resume_ui()

    def _finish_notify(self, kind, ev):
        """渲完/出错时发通知（提示音 + 任务栏闪烁 + toast 尽力而为）。

        过夜渲染人不在屏幕前，结果必须能穿过注意力盲区 —— 竞品 BRQ 的卖点
        "排队→挂机→走人→收通知"。失败也通知：早上应该知道"没渲完"而不是白等。
        demo 自检旁路：假任务不值得打扰（与 aftermath 的旁路对称）。
        """
        if self.demo:
            return
        if kind == "job_done":
            # `ok` 优先：「最后一帧渲完的同一瞬间点了停止」时 ok 和 cancelled 同时为真，
            # 这时说「渲染已取消」与「存档已按完成删掉」互相打脸（见 P-W3）
            if ev.get("ok"):
                title = "渲染完成"
            else:
                title = "渲染已取消" if ev.get("cancelled") else "渲染未完成"
        else:
            title = "渲染出错"
        # 结果文案直接复用进度模型的口径，别再拼一份
        msg = self.prog.status_text()
        r = notify.announce(self.root.winfo_id(), title, msg)
        self._log("%s（通知：提示音 %s · 任务栏闪烁 %s · toast %s）"
                  % (title, "✓" if r.get("beep") else "×",
                     "✓" if r.get("flash") else "×",
                     "✓" if r.get("toast") else "×"))

    def _maybe_aftermath(self, kind, ev):
        """渲完 → 按下拉选择执行关机/睡眠（60 秒倒计时，可取消）。

        只有「全部渲完」触发（决策在 guimodel.aftermath_plan：取消/失败不动作 ——
        用户在场或需要人来看原因）；demo 自检绝不触发。
        """
        if kind != "job_done" or self.demo:
            return
        plan = aftermath_plan(AFTERMATH_BY_LABEL.get(self.v_aftermath.get()),
                              bool(ev.get("ok")), bool(ev.get("cancelled")))
        if plan == AFTERMATH_SHUTDOWN:
            self._countdown("关机", power.SHUTDOWN_COUNTDOWN_SECONDS,
                            lambda: power.shutdown_after(0))
        elif plan == AFTERMATH_SLEEP:
            self._countdown("睡眠", power.SHUTDOWN_COUNTDOWN_SECONDS, power.sleep_now)

    def _countdown(self, action_name, seconds, fire):
        """倒计时弹窗：到 0 执行 fire()；点「取消」或关窗 = 不执行。

        刻意**不在弹窗前就排系统级关机**（`shutdown /t`）：万一本程序在这 60 秒里
        崩了，OS 倒计时照样执行 —— "崩了反而把机器关了"是错误方向；
        由本程序在 0 秒时才发动作，崩了就停在原地（安全侧）。

        弹窗句柄记在 `_pending_countdown`：用户在这 60 秒里点「开始渲染」开新任务时，
        `on_start` 会撤掉它 —— 否则机器会把刚开的新渲染关掉。
        """
        dlg = tk.Toplevel(self.root)
        dlg.title("任务完成 · 即将%s" % action_name)
        dlg.attributes("-topmost", True)
        dlg.resizable(False, False)
        ttk.Label(dlg, text="全部渲染完成，%d 秒后自动%s。" % (seconds, action_name),
                  padding=(18, 14, 18, 2)).pack()
        left = {"n": seconds}
        lbl = ttk.Label(dlg, text=str(seconds), style="Accent.TLabel",
                        font=("TkDefaultFont", 16, "bold"))
        lbl.pack(pady=(0, 8))

        def fire_now():
            self._pending_countdown = None
            dlg.destroy()
            ok, msg = fire()
            self._log("自动%s：%s" % (action_name, msg))

        def cancel(_e=None):
            self._pending_countdown = None
            dlg.destroy()
            self._log("已取消自动%s" % action_name)

        btns = ttk.Frame(dlg)
        btns.pack(pady=(0, 14))
        ttk.Button(btns, text="取消%s" % action_name, command=cancel).pack(
            side="left", padx=6)
        dlg.protocol("WM_DELETE_WINDOW", cancel)
        self._pending_countdown = (dlg, cancel)
        self._log("任务完成：%d 秒后自动%s（点「取消%s」可撤）"
                  % (seconds, action_name, action_name))

        def tick():
            if not dlg.winfo_exists():
                return
            left["n"] -= 1
            if left["n"] <= 0:
                fire_now()
                return
            lbl.configure(text=str(left["n"]))
            dlg.after(1000, tick)

        dlg.after(1000, tick)

    def _cancel_pending_countdown(self):
        """新渲染开始前撤掉挂起的关机/睡眠倒计时。

        不撤的话："渲完弹 60 秒倒计时 → 用户这期间配好新任务点开始 → 0 秒一到
        机器把新渲染关掉"。这是本功能最拧巴的隐藏路径（2026-10-05 复查发现）。
        """
        pending = self._pending_countdown
        if pending is None:
            return
        dlg, _cancel = pending
        self._pending_countdown = None
        if dlg.winfo_exists():
            dlg.destroy()
        self._log("已撤销上一次的自动关机/睡眠（开始了新任务）")

    def _flush_log(self):
        lines = self.log.drain()
        dropped = self.log.dropped
        if not lines and dropped == self._dropped_shown:
            return
        # 同一批日志共用一个时间戳：原生输出爆发时一批可能几百行，
        # 每行调一次 time.strftime 是白费；同批行本来就发生在同一瞬间。
        stamp = _stamp()
        # P1-2：先拼成一段再**一次** insert。原先是每行一次 Tcl 调用，
        # 一批 500 行 = 500 次往返，日志爆发时足够让界面卡一下。
        chunks = []
        # 丢过的日志必须**说出来**：静默丢日志等于静默丢证据（原生输出开满时会丢）
        if dropped > self._dropped_shown:
            chunks.append("[%s] （日志过快，已丢弃最早的 %d 行）\n"
                          % (stamp, dropped - self._dropped_shown))
            self._dropped_shown = dropped
        if lines:
            chunks.append("".join("[%s] %s\n" % (stamp, line) for line in lines))
        if not chunks:
            return
        self.txt.configure(state="normal")
        self.txt.insert("end", "".join(chunks))
        # P1-3：行数检查不必每批都做（`index()` 在长文本上也有成本）。
        # 每 10 批查一次；插入量本身就很大时立即查，避免一次性涨过头上限。
        self._flush_count = getattr(self, "_flush_count", 0) + 1
        if self._flush_count % 10 == 0 or len(lines) >= 200:
            n = int(self.txt.index("end-1c").split(".")[0])
            if n > LOG_MAX_LINES:
                # 别让日志无限长：超出上限就砍掉前面一半
                self.txt.delete("1.0", "%d.0" % (n - LOG_MAX_LINES // 2))
        self.txt.see("end")
        self.txt.configure(state="disabled")

    def _refresh(self):
        p = self.prog
        # P2-2：进度值没变就不写控件（空闲时 80ms 一次的重绘全都不必要）。
        # 用 0.1 的粒度比较：百分比显示本来就只有整数位有意义。
        value = round(p.fraction * 100, 1)
        if value != getattr(self, "_pb_value", None):
            self._pb_value = value
            self.pb["value"] = value
        if getattr(self, "_ui_v2", False):
            self._refresh_v2_status(p)
            return
        # 旧界面：状态 · ETA · 单帧 全在一行
        tail = " · ".join(x for x in (p.eta_text(), p.per_frame_text()) if x)
        text = p.status_text()
        self.lbl_status.configure(text=("%s　|　%s" % (text, tail)) if tail else text)

    def _set_text(self, widget, text):
        """只在文字真的变了才 configure —— 避免 80ms 心跳里无谓的重绘。

        tkinter 的 `Label.configure(text=)` 即使值相同也会走一遍 Tk 命令并触发
        重绘请求；v2 状态栏每 80ms 刷 3 个 Label，其中帧数/百分比常常几十秒
        不变。脏检查把这部分空转省掉（预计完成那行每秒才变一次，仍然照常更新）。
        """
        cache = getattr(self, "_text_cache", None)
        if cache is None:
            cache = self._text_cache = {}
        key = str(widget)
        if cache.get(key) == text:
            return
        cache[key] = text
        try:
            widget.configure(text=text)
        except Exception:
            pass

    def _refresh_v2_status(self, p):
        """v2 状态栏两行：帧数一行，时间一行（预计完成突出）。

        拆分依据：用户看到一半想换算剩余时间、看到一半想安排别的事——
        两个问题在不同时刻问出来，所以分开两行，互不干扰。
        """
        self._set_text(self.lbl_pct, "%d%%" % int(p.fraction * 100))

        # 行1：帧数 + 断点 + 队列位置
        l1 = []
        if p.total:
            l1.append("帧 %d / %d" % (p.done, p.total))
            rem = p.total - p.done
            if rem > 0:
                l1.append("剩余 %d 帧" % rem)
        if self._state_text:
            l1.append(self._state_text)
        if self._queue_pos_text:
            l1.append(self._queue_pos_text)
        self._set_text(self.lbl_prog, "　·　".join(l1) or "就绪")

        # 行2：时间流（已用 → 单帧 → 速度 → 还剩 → 预计完成）
        ts = []
        if p.elapsed:
            ts.append("已用 " + _fmt_secs(p.elapsed))
        if p.per_frame:
            ts.append("单帧 %.1f 秒" % p.per_frame)
            ts.append("速度 %d 帧/分" % max(1, int(60.0 / max(p.per_frame, 0.01))))
        if p.eta_sec:
            ts.append("还剩 " + _fmt_secs(p.eta_sec))
            ts.append("预计 %s 完成" % fmt_clock(time.time() + p.eta_sec))
        self._set_text(self.lbl_eta, "　·　".join(ts))

    def _refresh_state_label(self):
        info = state_summary(guess_state_path(self.v_output.get()))
        if info:
            text = "断点：已完成 %d/%d 帧" % (info["done"], info["total"])
        else:
            text = ""                          # v2：没有断点就不占状态行
        self._state_text = text
        if not getattr(self, "_ui_v2", False):
            self.lbl_state.configure(text=text or "断点：无")

    def _log(self, text):
        self.log.add(text)

    # ---------------- demo（自检/截图用）----------------
    def _setup_demo(self):
        """填一套可直接跑的示例配置，并用假 Blender 跑一轮（不走真 Blender）。"""
        import tempfile
        d = tempfile.mkdtemp(prefix="brc-demo-")
        blend = os.path.join(d, "demo.blend")
        with open(blend, "wb") as f:
            f.write(b"BLENDER-v5")
        self.v_blend.set(blend)
        # demo 走假 Blender，这里只需一个"存在"的可执行文件满足 core 的校验
        if not self.v_blender.get():
            self.v_blender.set(sys.executable)
        # 故意用**两段不连续**的帧（1-4 + 9-10）：截图/自检里就能看到多段功能的样子
        # （总帧数与早先的 1-6 相同，避免动到别人的预期）
        self._set_segments([new_segment("1", "4"), new_segment("9", "10")])
        self.v_output.set(os.path.join(d, "out", "frame_####"))
        self._inspected_path = blend      # 假工程，别真去调 Blender 读配置
        self.lbl_state.configure(text="demo 模式：用假 Blender 模拟 6 帧（分 1-4、9-10 两段）")
        self.root.after(300, self.on_start)


class QueuePanel(tk.Toplevel):
    """渲染队列窗口：多工程顺序渲染的清单。

    为什么先做成独立窗口，而不是塞进主界面：
    0.9.1 的单页布局里没有它的位置，而「布局到底怎么改」还没定。
    独立窗口的好处是，布局阶段既可以把它收进主窗口、也可以留成工具窗，
    **逻辑一行不用重写** —— 这也是整个迁移的策略：先把功能接通，再谈摆在哪。
    """

    COLS = (("name", "工程", 330), ("frames", "帧", 150), ("status", "状态", 70))

    def __init__(self, app):
        super().__init__(app.root)
        self.app = app
        self.title("渲染队列")
        self.transient(app.root)
        self.geometry("700x440")
        # 620 是按钮条的安全下限：显式 width 后总宽约 530px，留 90px 余量，
        # 用户拖窄窗口也不会再把某个按钮压没
        self.minsize(620, 320)

        body = ttk.Frame(self)
        body.pack(fill="both", expand=True, padx=10, pady=(10, 4))
        self.tree = ttk.Treeview(body, columns=[c[0] for c in self.COLS],
                                 show="headings", selectmode="browse")
        for key, title, width in self.COLS:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width,
                             anchor="center" if key == "status" else "w")
        sb = ttk.Scrollbar(body, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", self._on_activate)

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=10, pady=(0, 4))
        # ⚠️ 每个按钮都必须显式 width。ttk 在 clam 主题下不设 width 时，请求宽度
        # **恒为 103px，与文字长短无关**（实测：「移除」和「加入当前配置」都是 103）。
        # 7 个按钮 = 751px > 窗口 680px，pack 会把**最后分配的那个**压成 32px，
        # 「跑队列」就这么整个消失了 —— 剩下一个没文字的空按钮，看着像坏了。
        # 显式 width 之后总宽约 530px，留足余量。
        ttk.Button(bar, text="加入当前配置", width=13,
                   command=self.on_add).pack(side="left")
        ttk.Button(bar, text="移除", width=5, command=self.on_remove).pack(
            side="left", padx=(6, 0))
        ttk.Button(bar, text="上移", width=5,
                   command=lambda: self.on_move(-1)).pack(
            side="left", padx=(6, 0))
        ttk.Button(bar, text="下移", width=5,
                   command=lambda: self.on_move(1)).pack(
            side="left", padx=(6, 0))
        ttk.Button(bar, text="清空", width=5, command=self.on_clear).pack(
            side="left", padx=(6, 0))
        ttk.Button(bar, text="关闭", width=5, command=self.destroy).pack(
            side="right")
        self.btn_run = ttk.Button(bar, text="跑队列", width=7,
                                  style="Accent.TButton", command=self.on_run)
        self.btn_run.pack(side="right", padx=(0, 6))

        self.status = ttk.Label(self, text="", style="Muted.TLabel")
        self.status.pack(fill="x", padx=12, pady=(0, 8))

        self.refresh()

    # ---------- 数据 ----------
    def items(self):
        q = queue_store.load() or {}
        return q.get("items") or []

    def selected_id(self):
        sel = self.tree.selection()
        return sel[0] if sel else None

    def refresh(self):
        keep = self.selected_id()
        for iid in self.tree.get_children():
            self.tree.delete(iid)
        for i, item in enumerate(self.items(), 1):
            cfg = item.get("config") or {}
            name = os.path.basename(cfg.get("blend") or "") or "（空）"
            frames = cfg.get("frames") or []
            if not frames:
                span = "—"
            elif len(frames) == 1:
                span = "第 %d 帧" % frames[0]
            else:
                span = "%d-%d · %d 帧" % (min(frames), max(frames), len(frames))
            status = item.get("status") or "pending"
            self.tree.insert(
                "", "end", iid=item.get("id"),
                values=("%d. %s" % (i, name), span,
                        QUEUE_STATUS_TEXT.get(status, status)))
        if keep and self.tree.exists(keep):
            self.tree.selection_set(keep)
        n = len(self.items())
        running = bool(getattr(self.app, "_queue_active", False))
        self.status.configure(
            text="共 %d 项%s　·　双击一项可载入表单检查" % (
                n, "　·　队列正在跑" if running else ""))
        self.btn_run.configure(state="disabled" if running else "normal")

    # ---------- 动作 ----------
    def _on_activate(self, _event=None):
        iid = self.selected_id()
        if not iid:
            return
        item = next((x for x in self.items() if x.get("id") == iid), None)
        if item:
            self.app.apply_queue_item(item)

    def on_add(self):
        item = self.app.add_current_to_queue()
        if item:
            self.refresh()
            if self.tree.exists(item["id"]):
                self.tree.selection_set(item["id"])

    def on_remove(self):
        iid = self.selected_id()
        if not iid:
            return
        queue_store.remove(iid)
        self.refresh()

    def on_move(self, delta):
        iid = self.selected_id()
        if not iid:
            return
        queue_store.move(iid, delta)
        self.refresh()
        if self.tree.exists(iid):
            self.tree.selection_set(iid)

    def on_clear(self):
        n = len(self.items())
        if not n:
            return
        if messagebox.askokcancel("清空队列", "把队列里的 %d 项全部删掉？" % n,
                                  parent=self):
            queue_store.clear()
            self.refresh()

    def on_run(self):
        self.app.run_queue(self)

    def destroy(self):
        # 别让 app 留着一个已销毁的窗口引用（下次 open_queue 会拿它 winfo_exists）
        if getattr(self.app, "_queue_win", None) is self:
            self.app._queue_win = None
        super().destroy()


def run_gui(demo=False, cmd_factory=None, preset_blend=None, autostart_mode=False):
    """构造并启动界面（阻塞直到窗口关闭）。"""
    # ---- 单实例 ----
    # 渲染独占 GPU，且两个实例会互踩断点文件与输出图（Blender 官方 #37974 同款问题），
    # 所以界面只允许一个。方案用命名互斥量（微软推荐：崩溃自动回收、原子、无 PID 复用坑），
    # 不用锁文件 —— 残锁会把用户挡在门外。
    # `--demo`（自检）旁路：它写自己的临时目录，要能与真实例并存。
    lock = None
    # P0-3：线程异常与未捕获异常默认也只写 stderr（打包版等于消失）。
    # 统一落盘到程序目录的 crash-*.log，界面已建好时再往日志面板补一行。
    _app_ref = {"app": None}

    def _on_global_error(kind, exc, path):
        app = _app_ref.get("app")
        if app is None:
            return
        try:
            app.log.add("! %s 异常（%s: %s）—— 程序继续运行"
                        % ("线程" if kind == "thread" else "未捕获", type(exc).__name__, exc))
            if path:
                app.log.add("  崩溃记录：%s" % path)
        except Exception:
            pass

    crashlog.install_global_hooks(_on_global_error)

    root = tk.Tk()
    try:
        # DPI 校正要在套主题**之前**：主题里的复选框指示器是图片元素，
        # 图片不会跟着缩放自动变大 —— 必须在建它的时候就知道当前 DPI。
        root.tk.call("tk", "scaling", 1.3)      # 高 DPI 下别糊
    except Exception:
        pass
    theme.apply(root)                           # 深色主题要在建控件之前套上
    if not demo:
        ok, lock = applock.acquire()
        if not ok:
            # 已有实例在跑：把那个窗口调到前面，让用户明白"为什么没开出新窗口"。
            # 调不到（互斥量在、窗口不在的罕见情形）才弹框说明。
            if not applock.focus_window(WINDOW_TITLE):
                messagebox.showwarning(
                    "程序已经在运行",
                    "blender-render-console 已经有一个窗口在运行了（可能是开机自启拉起的"
                    "那个，正在续跑任务）。\n\n请到那个窗口里操作；本窗口即将关闭。",
                    parent=root)
            root.destroy()
            return 0
    try:
        _app_ref["app"] = App(root, demo=demo, cmd_factory=cmd_factory,
                              preset_blend=preset_blend,
                              autostart_mode=autostart_mode)
        root.mainloop()
    finally:
        applock.release(lock)
    return 0
