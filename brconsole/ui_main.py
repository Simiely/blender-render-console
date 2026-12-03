# -*- coding: utf-8 -*-
"""主界面布局 —— 按 `design/mockup_v9.html` 的结构搭建。

**只建控件、只转发**：业务逻辑一律在 `gui_app.App`（表单→配置、事件→状态、
日志缓冲则在 `guimodel` 纯逻辑层）。界面层不写判断，判断都下沉到 `guimodel`。

约定：
- 控件名必须与 `App` 里的引用一致（`btn_run` / `cmb_scene` / `lbl_frames` …）。
- 尺寸常量集中在文件顶部。
- 只有这一套界面（v0.16.0 起旧界面与 --ui 开关已删除）。
"""

import tkinter as tk
from tkinter import ttk

from . import theme
from .guimodel import (AFTERMATH_LABELS, DEFAULT_RETRY, DENOISE_CHOICES, DENOISERS,
                       DEVICES, ENGINES, FORMATS, RETRY_CHOICES,
                       SCENE_NEED_READ_LABEL, depth_choices, format_label,
                       retry_note)

# ---------------- 尺寸（与设计稿一一对应） ----------------
WIN_W, WIN_H = 1100, 900
MIN_W, MIN_H = 1000, 760
UPPER_H = 390        # 上区：左栏 + 详情
LEFT_W = 340         # 左栏：渲染队列
BAR_H = 42           # 操作条（兼状态栏）
GAP = 4
PAD = 8

# 行高与控件高。行高比控件高一档，多出来的就是行间距
ROW_H = 36
CTL_H = 24
LAB_W = 96


# ============================================================
# 入口
# ============================================================
def _fix_treeview_style():
    """theme 没配 Treeview —— 不配的话列标题是白底黑字，深色界面里像贴了一块膏药。"""
    style = ttk.Style()
    style.configure("Treeview", background=theme.PANEL2, foreground=theme.FG,
                    fieldbackground=theme.PANEL2, rowheight=30,
                    bordercolor=theme.BORDER, relief="flat")
    style.configure("Treeview.Heading", background=theme.NAV_BG,
                    foreground=theme.MUTED, relief="flat", padding=(6, 4))
    style.map("Treeview.Heading", background=[("active", theme.PANEL2)])
    style.map("Treeview",
              background=[("selected", theme.ACCENT_SOFT)],
              foreground=[("selected", theme.FG)])


def build(app, root):
    _layout(app, root)
    _fix_treeview_style()
    _build_queue(app, app.ui_left)
    _build_detail(app, app.ui_right)
    _build_bar(app, app.ui_bar)
    _build_log(app, app.ui_log)
    _hidden_controls(app)
    _wire(app)


def _hidden_controls(app):
    """兼容层：这些控件在 v2 里进了「程序设置」窗口，但旧方法还在读写它们。

    建出来、不 pack —— 控件存在（方法不炸），界面上不可见。
    P5 做设置窗口时把它们迁进去。
    """
    h = tk.Frame(app.ui_right, bg=theme.PANEL)
    app.chk_autostart = ttk.Checkbutton(h, text="开机自动启动",
                                        variable=app.v_autostart)
    app.chk_auto_resume = ttk.Checkbutton(h, text="启动时自动续跑",
                                          variable=app.v_auto_resume)
    app.lbl_autostart = ttk.Label(h, text="", style="Muted.TLabel")
    app.cmb_aftermath = ttk.Combobox(h, textvariable=app.v_aftermath, width=14,
                                     state="readonly",
                                     values=[l for l, _ in AFTERMATH_LABELS])
    app.cmb_blender_ver = ttk.Combobox(h, textvariable=app.v_blender_ver,
                                       width=16, state="readonly", values=[])
    app.chk_native = ttk.Checkbutton(h, text="原生输出", variable=app.v_native)
    app.lbl_state = ttk.Label(h, text="")


def _wire(app):
    """P3：把命令接到 App 的现有方法上。队列（P4）和程序设置（P5）另做。"""
    app.btn_inspect.config(command=lambda: app.on_inspect(force=True))
    app.cmb_scene.bind("<<ComboboxSelected>>", lambda _e: app.on_scene_change())
    app.cmb_format.bind("<<ComboboxSelected>>", lambda _e: app._on_format_changed())
    app.cmb_retry.bind("<<ComboboxSelected>>", lambda _e: app._sync_retry_note())
    app.btn_add_segment.config(command=app.on_add_segment)
    app.btn_pick_output.config(command=app.pick_output)
    app.btn_start.config(command=app.on_start)
    app.btn_stop.config(command=app.on_stop)
    app.btn_open.config(command=app.open_output_dir)
    app.btn_clear_state.config(command=app.clear_state)
    app.btn_clear_log.config(command=app.clear_log)
    app.btn_program.config(command=app.open_program_settings)
    # P4：队列按钮与选中联动
    app.btn_queue_add.config(command=app.queue_add_project)
    app.btn_queue_run.config(command=app.queue_run)
    app.btn_queue_copy.config(command=app.queue_copy)
    app.btn_queue_remove.config(command=app.queue_remove)
    app.btn_queue_up.config(command=lambda: app.queue_move(-1))
    app.btn_queue_down.config(command=lambda: app.queue_move(1))
    app.qtree.bind("<<TreeviewSelect>>", lambda _e: app.queue_tree_selected())


# ============================================================
# P1 骨架：四个容器
# ============================================================
def _layout(app, root):
    root.geometry("%dx%d" % (WIN_W, WIN_H))
    root.minsize(MIN_W, MIN_H)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=0)
    root.rowconfigure(1, weight=0)
    root.rowconfigure(2, weight=1)

    # 上区高度由内容决定，日志吃剩余 —— 固定 390 在 125% 缩放下装不下
    upper = tk.Frame(root, bg=theme.BG)
    upper.grid(row=0, column=0, sticky="ew", padx=PAD, pady=(PAD, GAP // 2))
    upper.columnconfigure(1, weight=1)
    upper.rowconfigure(0, weight=1)

    left = tk.Frame(upper, bg=theme.PANEL, width=LEFT_W,
                    highlightthickness=1, highlightbackground=theme.BORDER)
    left.grid(row=0, column=0, sticky="nsew")
    left.grid_propagate(False)

    right = tk.Frame(upper, bg=theme.PANEL,
                     highlightthickness=1, highlightbackground=theme.BORDER)
    right.grid(row=0, column=1, sticky="nsew", padx=(GAP, 0))

    bar = tk.Frame(root, bg=theme.PANEL2, height=BAR_H,
                   highlightthickness=1, highlightbackground=theme.BORDER)
    bar.grid(row=1, column=0, sticky="ew", padx=PAD, pady=(GAP // 2, GAP // 2))
    bar.grid_propagate(False)

    logbox = tk.Frame(root, bg=theme.PANEL,
                      highlightthickness=1, highlightbackground=theme.BORDER)
    logbox.grid(row=2, column=0, sticky="nsew", padx=PAD, pady=(GAP // 2, PAD))

    app.ui_upper = upper
    app.ui_left = left
    app.ui_right = right
    app.ui_bar = bar
    app.ui_log = logbox


# ============================================================
# 左栏：渲染队列
# ============================================================
def _build_queue(app, parent):
    head = tk.Frame(parent, bg=theme.PANEL)
    head.pack(fill="x", padx=10, pady=(9, 5))
    tk.Label(head, text="渲染队列", bg=theme.PANEL, fg=theme.FG,
             font=("Microsoft YaHei UI", 9, "bold")).pack(side="left")
    app.lbl_queue_count = tk.Label(head, text="0 项", bg=theme.PANEL,
                                   fg=theme.MUTED, font=("Microsoft YaHei UI", 8))
    app.lbl_queue_count.pack(side="right")

    # 列表本体：三列。序号并在工程名里，省一列宽度
    wrap = tk.Frame(parent, bg=theme.PANEL)
    wrap.pack(fill="both", expand=True, padx=10, pady=(0, 0))

    cols = ("name", "frames", "status")
    app.qtree = ttk.Treeview(wrap, columns=cols, show="headings",
                             selectmode="browse")
    app.qtree.heading("name", text="工程", anchor="w")
    app.qtree.heading("frames", text="帧数", anchor="e")
    app.qtree.heading("status", text="状态", anchor="e")
    app.qtree.column("name", width=178, anchor="w", stretch=True)
    app.qtree.column("frames", width=56, anchor="e", stretch=False)
    app.qtree.column("status", width=56, anchor="e", stretch=False)

    sb = ttk.Scrollbar(wrap, orient="vertical", command=app.qtree.yview,
                       style=theme.SCROLL_STYLE)
    app.qtree.configure(yscrollcommand=sb.set)
    app.qtree.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    # 操作区
    btns = tk.Frame(parent, bg=theme.PANEL)
    btns.pack(fill="x", padx=10, pady=(8, 9))

    app.btn_queue_add = ttk.Button(btns, text="＋ 添加工程",
                                   style="Accent.TButton", width=20)
    app.btn_queue_add.pack(fill="x")

    # 跑队列：从第一项「待跑/失败」开始依次跑，已完成的自动跳过。
    # 之前左栏只能增删排序，没有入口把这套推进逻辑激活 —— 队列等于摆设，
    # 用户只能逐项点「开始渲染」，队列状态也永远停在「待跑」。
    app.btn_queue_run = ttk.Button(btns, text="▶ 跑队列（跳过已完成）")
    app.btn_queue_run.pack(fill="x", pady=(6, 0))

    row2 = ttk.Frame(btns)
    row2.pack(fill="x", pady=(6, 0))
    for i, (attr, text) in enumerate((("btn_queue_copy", "复制"),
                                      ("btn_queue_remove", "移除"),
                                      ("btn_queue_up", "上移"),
                                      ("btn_queue_down", "下移"))):
        b = ttk.Button(row2, text=text, width=6)
        b.pack(side="left", expand=True, fill="x", padx=(0 if i == 0 else 4, 0))
        setattr(app, attr, b)


# ============================================================
# 右侧：当前项详情
# ============================================================
def _build_detail(app, parent):
    # ⚠️ 标签列不能给 weight —— 给了它就会把多余宽度全吃掉（曾因此把
    #    控件区挤到 470px，右侧内容被截断）。只给控件列 weight。
    parent.columnconfigure(0, minsize=LAB_W)
    parent.columnconfigure(1, weight=1)
    parent.rowconfigure(9, weight=1)

    # ---- 标题行：文件名 / 读取状态 / 读取按钮 ----
    head = ttk.Frame(parent)
    # ⚠️ 必须 columnspan=2：head 在 column 0 时，里面的文件名（~350px）会把
    #    标签列撑宽，整个详情区的控件被推到中间，标签和控件之间一片空白（P-12）
    head.grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(9, 4))
    head.columnconfigure(1, weight=1)      # 中间的空状态标签吃掉宽度，按钮才贴右

    app.lbl_current = ttk.Label(head, text="未选择工程", style="TLabel")
    app.lbl_current.grid(row=0, column=0, sticky="w")
    app.lbl_inspect = ttk.Label(head, text="", style="Muted.TLabel")
    app.lbl_inspect.grid(row=0, column=1, sticky="e", padx=(0, 8))
    app.btn_inspect = ttk.Button(head, text="读取配置", width=10)
    app.btn_inspect.grid(row=0, column=2, sticky="e")

    parent.columnconfigure(0, minsize=LAB_W)      # 标签列固定像素，不用字符数

    def _row(r, label):
        """一行：左侧定宽标签 + 右侧控件区。返回承载控件区的 Frame。"""
        ttk.Label(parent, text=label).grid(
            row=r, column=0, sticky="w", padx=(12, 0), pady=5)
        box = ttk.Frame(parent)
        box.grid(row=r, column=1, sticky="ew", padx=(0, 12),
                 pady=(ROW_H - CTL_H) // 2)
        return box

    # ---- 1 场景 ----
    b = _row(1, "场景")
    app.cmb_scene = ttk.Combobox(b, textvariable=app.v_scene, width=26,
                                 state="disabled", values=[SCENE_NEED_READ_LABEL])
    app.cmb_scene.pack(side="left")
    app.lbl_scene = ttk.Label(b, text="读取工程配置后可用", style="Muted.TLabel")
    app.lbl_scene.pack(side="left", padx=(10, 0))

    # ---- 2 引擎 / 采样 ----
    b = _row(2, "引擎 / 采样")
    ttk.Combobox(b, textvariable=app.v_engine, width=17, state="readonly",
                 values=[v for _, v in ENGINES]).pack(side="left")
    ttk.Label(b, text="采样").pack(side="left", padx=(10, 3))
    ttk.Entry(b, textvariable=app.v_samples, width=7).pack(side="left")
    ttk.Label(b, text="留空＝保持工程设置", style="Muted.TLabel").pack(
        side="left", padx=(8, 0))

    # ---- 3 设备 / 分辨率 ----
    b = _row(3, "设备 / 分辨率")
    ttk.Combobox(b, textvariable=app.v_device, width=9, state="readonly",
                 values=[v for _, v in DEVICES]).pack(side="left")
    ttk.Label(b, text="宽").pack(side="left", padx=(12, 3))
    ttk.Entry(b, textvariable=app.v_w, width=6).pack(side="left")
    ttk.Label(b, text="×").pack(side="left", padx=3)
    ttk.Entry(b, textvariable=app.v_h, width=6).pack(side="left")
    ttk.Label(b, text="百分比").pack(side="left", padx=(12, 3))
    ttk.Entry(b, textvariable=app.v_pct, width=5).pack(side="left")
    ttk.Label(b, text="%").pack(side="left", padx=(3, 0))

    # ---- 4 格式 / 位数 ----
    b = _row(5, "格式 / 位数")
    app.cmb_format = ttk.Combobox(b, textvariable=app.v_format, width=24,
                                  state="readonly",
                                  values=[format_label(s[0]) for s in FORMATS])
    app.cmb_format.pack(side="left")
    ttk.Label(b, text="位数").pack(side="left", padx=(12, 3))
    app.cmb_depth = ttk.Combobox(b, textvariable=app.v_depth, width=8,
                                 state="disabled",
                                 values=depth_choices(FORMATS[0][0]))
    app.cmb_depth.pack(side="left")

    # ---- 4 降噪（仅 Cycles）----
    b = _row(4, "降噪")
    ttk.Combobox(b, textvariable=app.v_denoise, width=13, state="readonly",
                 values=[v for _, v in DENOISE_CHOICES]).pack(side="left")
    app.cmb_denoiser = ttk.Combobox(b, textvariable=app.v_denoiser, width=22,
                                    state="readonly",
                                    values=[v for _, v in DENOISERS])
    app.cmb_denoiser.pack(side="left", padx=(8, 0))
    ttk.Label(b, text="仅 Cycles 有效；OptiX 需 N 卡",
              style="Muted.TLabel").pack(side="left", padx=(8, 0))

    def _sync_denoiser(*_a):
        # 明确"关闭"时降噪器没有意义 —— 禁用而不是清空（清空会丢用户已选项）
        app.cmb_denoiser.configure(
            state="disabled" if app.v_denoise.get() == "OFF" else "readonly")
    app.v_denoise.trace_add("write", _sync_denoiser)
    _sync_denoiser()

    # ---- 5 集合显示 ----
    b = _row(6, "集合显示")
    app.collections_box = ttk.Frame(b)
    app.collections_box.pack(fill="x")
    app.collections_hint = ttk.Label(
        app.collections_box, text="读取工程配置后出现；勾选＝渲染时显示",
        style="Muted.TLabel")
    app.collections_hint.pack(anchor="w")
    app._collection_vars = {}

    # ---- 6 帧范围（可向下增长，所以放在输出目录上方）----
    segrow = ttk.Frame(parent)
    segrow.grid(row=7, column=0, columnspan=2, sticky="ew", padx=(12, 12), pady=5)
    segrow.columnconfigure(0, minsize=LAB_W)
    segrow.columnconfigure(1, weight=1)
    ttk.Label(segrow, text="帧范围").grid(row=0, column=0, sticky="nw", padx=(0, 0))

    app.seg_box = ttk.Frame(segrow)
    app.seg_box.grid(row=0, column=1, sticky="ew")
    app.seg_box.columnconfigure(0, weight=1)
    app.seg_rows = ttk.Frame(app.seg_box)
    app.seg_rows.grid(row=0, column=0, sticky="w")
    app._seg_rows = []

    segbtns = ttk.Frame(app.seg_box)
    segbtns.grid(row=1, column=0, sticky="w", pady=(4, 0))
    app.btn_add_segment = ttk.Button(segbtns, text="＋ 添加一段", width=12)
    app.btn_add_segment.pack(side="left")
    ttk.Label(segbtns, text="多段不连续时用；每段可单独设步长；重复帧只渲一次",
              style="Muted.TLabel").pack(side="left", padx=(10, 0))

    app.lbl_frames = ttk.Label(app.seg_box, text="", style="Muted.TLabel")
    app.lbl_frames.grid(row=2, column=0, sticky="w", pady=(3, 0))

    # ---- 7 输出目录 ----
    b = _row(8, "输出目录")
    app.ent_output = ttk.Entry(b, textvariable=app.v_output)
    app.ent_output.pack(side="left", fill="x", expand=True)
    app.btn_pick_output = ttk.Button(b, text="选择", width=8)
    app.btn_pick_output.pack(side="left", padx=(6, 0))

    # ---- 空白：把运行方式推到底 ----
    spacer = tk.Frame(parent, bg=theme.PANEL)
    spacer.grid(row=9, column=0, columnspan=2, sticky="nsew")

    # ---- 8 运行方式（弱化：灰色小字、不参与标签栅格）----
    foot = tk.Frame(parent, bg=theme.PANEL)
    foot.grid(row=10, column=0, columnspan=2, sticky="ew", padx=12, pady=(4, 8))

    tk.Frame(foot, bg=theme.BORDER, height=1).pack(fill="x", pady=(0, 6))

    line = tk.Frame(foot, bg=theme.PANEL)
    line.pack(fill="x")

    app.chk_resume = ttk.Checkbutton(line, text="断点续跑", variable=app.v_resume)
    app.chk_resume.pack(side="left")
    ttk.Label(line, text="失败重试", style="Muted.TLabel").pack(
        side="left", padx=(16, 6))
    app.cmb_retry = ttk.Combobox(line, textvariable=app.v_retry, width=20,
                                 state="readonly", values=list(RETRY_CHOICES))
    app.cmb_retry.pack(side="left")
    app.lbl_retry_note = ttk.Label(line, text=retry_note(DEFAULT_RETRY),
                                   style="Muted.TLabel")
    app.lbl_retry_note.pack(side="left", padx=(10, 0))

    app.btn_program = ttk.Button(line, text="⚙ 程序设置", width=11)
    app.btn_program.pack(side="right")


# ============================================================
# 操作条：左动作 / 右状态
# ============================================================
def _build_bar(app, parent):
    left = tk.Frame(parent, bg=theme.PANEL2)
    left.pack(side="left", padx=8, pady=6)

    app.btn_start = ttk.Button(left, text="▶ 开始渲染", width=12,
                               style="Accent.TButton")
    app.btn_start.pack(side="left")
    app.btn_stop = ttk.Button(left, text="■ 停止", width=8, state="disabled")
    app.btn_stop.pack(side="left", padx=6)
    app.btn_open = ttk.Button(left, text="打开输出目录", width=12)
    app.btn_open.pack(side="left")

    # 右侧两行状态：帧数 / 时间
    right = tk.Frame(parent, bg=theme.PANEL2)
    right.pack(side="right", padx=(0, 10), pady=4)

    # 两行都是**容器**：实际文字由 `App._fill_segments()` 按片段铺 Label，
    # 这样"剩余 32 帧 / 还剩 5 分 28 秒 / 预计 15:58 完成"能单独突出，
    # 其余（帧数、已用、单帧、速度、断点）保持灰字弱化。
    app.prog_line = tk.Frame(right, bg=theme.PANEL2)
    app.prog_line.pack(anchor="e")
    app.eta_line = tk.Frame(right, bg=theme.PANEL2)
    app.eta_line.pack(anchor="e", pady=(1, 0))


# ============================================================
# 进度与日志
# ============================================================
def _build_log(app, parent):
    head = tk.Frame(parent, bg=theme.PANEL)
    head.pack(fill="x", padx=10, pady=(9, 6))

    app.pb = ttk.Progressbar(head, orient="horizontal", mode="determinate",
                             maximum=100)
    app.pb.pack(side="left", fill="x", expand=True)

    app.lbl_pct = tk.Label(head, text="", bg=theme.PANEL, fg=theme.FG,
                           font=("Microsoft YaHei UI", 8))
    app.lbl_pct.pack(side="left", padx=(10, 0))

    app.btn_clear_log = ttk.Button(head, text="清空日志", width=9,
                                   style="Ghost.TButton")
    app.btn_clear_log.pack(side="right")
    app.btn_clear_state = ttk.Button(head, text="清空断点", width=9,
                                     style="Ghost.TButton")
    app.btn_clear_state.pack(side="right", padx=(0, 6))

    body = tk.Frame(parent, bg=theme.PANEL)
    body.pack(fill="both", expand=True, padx=10, pady=(0, 9))

    app.txt = tk.Text(body, wrap="word", font=("Consolas", 9), relief="flat",
                      bd=0, state="disabled", **theme.log_widget_colors())
    sb = ttk.Scrollbar(body, orient="vertical", command=app.txt.yview,
                       style=theme.SCROLL_STYLE)
    app.txt.configure(yscrollcommand=sb.set)
    app.txt.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    # 状态行（P5 用，先建好不显示）
    app.lbl_status = ttk.Label(parent, text="", style="Muted.TLabel")
