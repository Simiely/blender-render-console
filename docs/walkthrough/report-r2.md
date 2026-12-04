---
id: docs.walkthrough.report-r2
title: "UI v2 真机走查报告（第 2 轮）"
summary: "v2 界面真机首跑发现的问题、证据链与修复结论（P-16 ~ P-18）。"
type: reference
kind: report
status: resolved
owner: "@simiely"
topics: [blender, quality]
source_type: doc
source: "docs/walkthrough/report-r2.md"
last_reviewed: 2026-12-03
related: []
---
# UI v2 真机走查报告（第 2 轮）

> **当前对应坑位**（历史正文保持原样，仅加入口）：[P-047](../pitfalls/047-tkinter-dynamic-grid-rows.md)、[P-048](../pitfalls/048-text-wrap-none-clips.md)、[P-052](../pitfalls/052-ttk-image-gc.md)、[P-062](../pitfalls/062-demo-must-not-touch-real-store.md)、[P-065](../pitfalls/065-tkinter-after-heartbeat-finally.md)、[P-066](../pitfalls/066-form-reload-preserve-edits.md)、[P-069](../pitfalls/069-list-backfill-on-start.md)、[P-077](../pitfalls/077-ui-state-machine-wiring.md)


> 走查对象：`blender-render-console` UI v2（`design/mockup_v9.html` 的实现）
> 素材：`docs/walkthrough/scenarios.md`（S-01 ~ S-33）；新增 v2 专属链 V-01 ~ V-05
> 能力清单：`docs/walkthrough/capabilities.md`（C-01 ~ C-63）
> 触发：真机首跑（12-03 14:29~14:36）用户报"集合没反应 + 渲染中日志没输出"
> 方法：现场抓图 + 磁盘对账 + AST 静态交叉核对；源码环境无 tkinter，界面层不做动态 import
> 日期：2026-12-03

## 总体结论

**用户报的"日志没输出"不是渲染问题，是 UI 心跳死了。** 磁盘上 97 帧全渲完（14:34），
界面日志和状态栏冻在 14:29:50 的帧 2 —— 这类"后台正常、界面假死"的缺陷，单靠读代码
和跑单测都照不到（单测不碰 tkinter，`after` 循环无测试覆盖）。本轮 3 个问题全部修复：
2 个用户直接报的、1 个走查顺带发现的同类隐患。

与第 1 轮报告对照：P-W1/P-W2 的形态是"算出来没人接"；本轮 P-16 是"异常没人接"、
P-17 是"用户选择没人接" —— **同一类接缝缺陷在新界面上换了地方重演**。

## 问题清单

| 编号 | 级别 | 问题 | 位置 | 受影响链路 | 影响 |
|---|---|---|---|---|---|
| P-16 | 🔴 真缺陷 | 渲染中日志/进度/状态栏整片冻结，但渲染线程照跑、图照出 | `gui_legacy.py` `_poll`（原仅 `except queue.Empty`） | V-01 S-01 S-21 S-26 | 用户误判卡死而点停止，或以为日志功能坏了；实际任务正常完成 |
| P-17 | 🟡 UX/功能 | 集合勾选"没反应"：重读配置抹掉手选；无即时回显；日志不提集合 | `_fill_from_detail` / `_set_collections` / `_launch` | V-02 V-03 | 隐藏集合没下发，渲出来的图带上了本想藏掉的东西 |
| P-18 | 🟡 隐患 | 队列推进链上一次性 `after` 无异常保护，单步异常→整条队列静默停 | `_run_next_queue_item` / `_queue_finished` | V-04 S-12 | 队列停在中途且无任何提示，断点还挂着 running |

## P-16 的直接证据（磁盘 vs 界面）

```
界面抓图 14:36：日志末行 [12-03 14:29:50] ✓ 帧 2 完成 2.6s（2/97）
                状态栏 帧 2/97 · 剩余 95 帧
磁盘 14:34：261201_particle_fixed_0097.png 已写入
断点文件：done 97 / total 97，failed {}
```

根因：

```python
# 修前
def _poll(self):
    try:
        while True:
            kind, ev = self.q.get_nowait()
            self._handle(kind, ev)
    except queue.Empty:
        pass
    self._flush_log()
    self._refresh()
    self.root.after(POLL_MS, self._poll)   # ← 上面任一处抛异常，这行永远到不了
```

修法：事件逐条兜异常、三段各自兜、`after` 放进 `finally`；新增 `_ui_error`
把异常写进日志（同类 30 秒只报一次，避免坏事件每 80ms 刷屏）。

## P-17 的三重根因

1. **重读配置抹手选**：`_fill_from_detail` 无条件调 `_set_collections` 按工程
   `hide_render` 现状重建勾选区 → 用户取消的勾选被重置回全选，`hidden_collections` 变回 `[]`。
2. **无即时反馈**：Checkbutton 没 `command`，勾选后界面不显示当前隐藏了哪些。
3. **日志零提示**：只有 driver 回读成功才 emit `collections_hidden`；`hidden` 为空时
   整条日志一个字都不提集合 —— 坑 35「界面开关必须能从外部观察到效果」的同款。

修法：重读同一工程时保留 `preferred_hidden`；勾选即回显"已隐藏 N 个：…"；
`_launch` 在开始渲染日志里明确写出本次隐藏集合（或"全部参与渲染"）。

## P-18 的链路

`_run_next_queue_item` 的 `after(200, ...)` 和 `_queue_finished` 的 `after(400, ...)`
都是推进队列的唯一入口。前者若 `apply_queue_item` / `on_start` 抛异常就到不了 `after`；
后者在 `_handle` 里跑，异常虽被 `_poll` 兜住，但那样下一步也不会排 —— 队列静默停。
修法：统一走 `_queue_step` 钩子（单步异常留痕 + 纠正状态 + 继续推进），
`_queue_finished` 用 `try/finally` 保证 `after` 一定注册。

## 新增素材（v2 专属链）

**V-01 | L9·渲染中界面事件处理抛异常**
操作链：渲染中注入一个会让 `_handle` 抛异常的事件（如坏 native 行 / 异常回调）
预期：该事件被 `_ui_error` 记进日志并跳过；日志、进度、状态栏继续刷新；渲染不受影响
覆盖：C-23 C-50 C-51 C-53 等级：深度

**V-02 | L2·集合勾选 → 重读配置 → 再渲染**
操作链：读工程 → 取消勾选某集合 → 再点一次「读取配置」→ 开始渲染
预期：勾选态保留；提示行显示"已隐藏 1 个：X"；开始渲染日志写明隐藏集合；存档 `hidden_collections` 含 X
覆盖：C-13 C-30 等级：深度

**V-03 | L3·集合勾选即时回显**
操作链：连续勾选/取消多个集合
预期：每次点击提示行立刻更新隐藏个数与名字，不等到渲染
覆盖：C-13 等级：快速

**V-04 | L4·队列某项崩溃后自动推进**
操作链：队列 3 项，第 2 项配置为坏（blender 路径失效）→ 跑队列
预期：第 2 项标 failed 并写日志；第 3 项照常开跑；不停在中途
覆盖：C-33 C-30 等级：深度

**V-05 | L5·日志丢弃与心跳共存**
操作链：原生输出狂刷 + 注入坏事件
预期：`LogModel` 丢弃计数显式声明；心跳不因日志异常而停（两段各自兜异常）
覆盖：C-23 C-53 等级：深度

**V-06 | L3·启动时的历史队列可见性**（真机第二轮反馈）
操作链：上次渲染留下 1 项 pending → 关程序 → 重开 → 观察左栏
预期：一打开就显示那 1 项；再「＋添加工程」变 2 项，符合"旧的+新的"直觉
修前：打开是空的，加一个才变 2 项（旧项一直都在 queue.json，只是没回填）
覆盖：C-10 C-30 等级：深度

**V-07 | L4·配置目录迁移不丢历史任务**
操作链：旧版在 `%LOCALAPPDATA%\blender-render-console` 留下 pending/queue/prefs
→ 升级到 0.13.1 首次启动
预期：三份文件搬到程序目录下 `blender-render-console\`；历史队列照常显示、断点可续；
第二次启动不再重复搬（迁移标记）；`BRC_STORE_DIR` 仍能把存档整体隔离到临时目录
覆盖：C-03 C-32 C-62 等级：深度

## 走查验证的良好点

1. **数据层依然扎实**（延续第 1 轮）：断点 97/97 原子落盘，崩溃重启 6 次后仍完整续跑 ——
   这次故障恰恰反证了内核的健壮：界面全死了，渲染照样自动完成。
2. **集合语义单点转换**：`hidden_from_checks` / `checks_from_hidden` 一对纯函数在
   `guimodel/form.py`，界面与底层字段语义相反只在这一处转换，没有多处各写一遍。
3. **业务与布局分离**：v2 只建控件、业务全在 `gui_legacy.App`，两界面共用同一批业务方法 ——
   本次三处修复都只动业务层，旧界面自动受益。
4. **AST 交叉核对控件引用**：`ui_v2.py` 建 47 个控件/变量，`gui_legacy.py` 引用 187 个属性，
   差集里的 `ent_blend`/`btn_run`/`btn_queue` 经核实全部属于旧界面或队列窗口类，v2 路径无悬空引用。

## 结论三问

**1. 链路逻辑通顺吗？** 主干通。三处缺陷都在"异步/事件接缝"上：心跳异常没人接、
用户选择没人接、队列推进异常没人接 —— 与第 1 轮的接缝缺陷同构。

**2. 是补丁叠补丁吗？** 不是。P-16 把 `after` 收进 `finally` 是结构性修复；
P-17 的保留手选走 `preferred_hidden` 单点入口；P-18 用 `_queue_step` 统一推进钩子。
三者都消除了"同一件事两处各写一遍"的隐患。

**3. 会无法操作/出 bug 吗？** 修前会"界面假死但任务在跑"——最危险的是用户误判后点停止。
修后异常会在日志里显式留痕，心跳与队列推进都不再被单点异常打断。

## 建议（本次已执行）

- ✅ 三处修复均已落到 `gui_legacy.py`（备份 `gui_legacy.before-pollfix.py`）
- ✅ 重新打包 exe，打包五项自检通过（含完整流水线产出 3 张图）
- ✅ 真机替换脚本 `D:\Tool\更新到修复版.cmd`（先关程序再覆盖，自动备份旧版）
- ⬜ 长期：把 `after` 回调的异常保护做成通用装饰器/工具，避免下次再漏
- ⬜ 长期：给 `_poll` 心跳加一条可观测指标（如日志记录每 N 次心跳），便于无人值守时发现假死
