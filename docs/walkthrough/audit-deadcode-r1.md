---
id: docs.walkthrough.audit-deadcode-r1
title: "代码体检报告（死代码与模块化）· 第 1 轮"
summary: "全量静态审计的死代码清单、删除记录、模块化取舍与性能优化。"
type: reference
kind: report
status: resolved
owner: "@simiely"
topics: [quality]
source_type: doc
source: "docs/walkthrough/audit-deadcode-r1.md"
last_reviewed: 2026-12-03
related: []
---
# 代码体检报告（死代码与模块化）· 第 1 轮

> **当前对应坑位**（历史正文保持原样，仅加入口）：[P-044](../pitfalls/044-fake-vs-real-constant-drift.md)、[P-050](../pitfalls/050-single-expansion-primitive.md)、[P-056](../pitfalls/056-dead-field-no-consumer.md)、[P-060](../pitfalls/060-module-name-stdlib-shadow.md)、[P-070](../pitfalls/070-file-length-not-split-signal.md)、[P-072](../pitfalls/072-duplicate-method-override.md)、[P-073](../pitfalls/073-remove-ui-five-things.md)


> 对象：`blender-render-console` v0.13.1（92 个 py / 24,216 行；`brconsole/` 51 文件 12,872 行；tests 5,800 行）
> 方法：AST 静态分析（定义 vs 全仓库引用，含 tests/tools）+ 逐个人工核实 + 真机上下文
> 日期：2026-12-03

## 结论先行

**能安全删的死代码删了 13 处；不建议现在做大拆分。** 理由见"模块化取舍"。
做了两项零行为变化的性能优化（状态栏脏检查、批量日志时间戳）。

## 1. 死代码清单与处理

判定标准：**全仓库（含测试/文档）零引用**才算死。一次引用 = 活代码，哪怕只有一处。

| 定义 | 位置 | 判定依据 | 处理 |
|---|---|---|---|
| `EtaEstimator.has_baseline` | eta.py:46 | 零引用；`snapshot()` 给了更完整的口径 | ✅ 删 |
| `EtaEstimator.eta_epoch` | eta.py:88 | 零引用；`snapshot()` 取代 | ✅ 删 |
| `FormModel.default_blend_dir` | form.py:305 | 零引用 | ✅ 删 |
| `FormModel.as_dict` | form.py:431 | 零引用 | ✅ 删 |
| `App.on_close_settings` | gui_legacy.py:1813 | 零引用（设置窗口关闭走 `WM_DELETE_WINDOW`） | ✅ 删 |
| `QueueController._on_queue_drag_start/_move/_end` | gui/queue_controller.py:219-225 | 零引用；`ui_leftqueue.py:201-211` 有完整实现，这三个是没接线的半成品 | ✅ 删 |
| `LeftQueuePanel.selected_index` | ui_leftqueue.py:261 | 零引用 | ✅ 删 |
| `Overview.set_item` | ui_overview.py:76 | 零引用 | ✅ 删 |
| `ProjectPanel.set_scenes` | ui_project.py:83 | 零引用 | ✅ 删 |
| `uikit.QueueList / ActionBar` | uikit.py:392/582 | 零实例化；但属可复用组件 API | ⬜ 保留（见下） |
| `ViewProtocol.set_scene_values / set_depth_values` | view_contract.py:79/81/245/250 | 契约方法，实现在 gui_view_new | ⬜ 保留（契约完整性） |

**为何保留 `QueueList`/`ActionBar`**：它们是 `uikit` 的公共组件，零实例化只说明当前 UI 没用，
但删除会削弱组件库，且无法证明将来不会用。按"宁可留一个未用组件，不要删一个正在被动态加载的类"。

**误报排除**：初版 AST 把 `command=self.pick_output`、`target=self._poll` 这类
"函数作为值传递"当成零引用。修正口径后，`gui_legacy.py` 里 25 个"零调用"方法只剩 1 个真死。

## 2. 模块化取舍（重点）

### 现状：三套界面体系并存

| 体系 | 文件 | 行数 | 状态 |
|---|---|---|---|
| v2（默认） | `ui_v2.py` + `gui_legacy.py` 的共用业务 | ~2,100 | 默认入口 |
| 视图契约（v0.11） | `gui/` 包 9 控制器 + `view_contract.py` + `gui_view_new.py` + `ui_*.py` + `uikit.py` | ~4,200 | `--ui=current` 可用，2 个测试文件在用 |
| 旧两列界面 | `gui_legacy._build_legacy` + `QueuePanel` + 15 专属方法 | ~660 | `BRC_UI_LEGACY=1` 回退 |

`App` 类 88 方法 / 2,002 行，其中旧界面专属约 508 行，另有顶层 `QueuePanel` 151 行。

### 为什么不做激进拆分

按外部实践（SRP / 上帝类识别 / GRASP 信息专家 / 逐步提取）逐条对照：

1. **这个项目的"上帝类"是历史兼容层，不是职责混乱**。`gui_legacy.App` 的两个界面共用
   同一批业务方法（交接文档的核心约定），拆开会让"改业务只改一处"这条防线失效。
2. **按数据归属拆**。88 个方法共享大量 `self.*` 状态（`form/prog/log/q/job/...`），
   硬拆成 mixin 会变成互相调用碎块 —— 这正是检索资料里警告的"从第一行 __init__ 就埋雷"。
3. **拆分不直接提升稳定性**。本项目最近 5 个真 bug（P-15~P-19）全部是"接缝"问题
   （异常没人接 / 选择没人接 / 状态没回填），与文件长度无关；模块拆分照不到这些洞。
4. **变更半径可控**。已有 `tools/check_boundaries.py`（tkinter 白名单）、`repo-kit` 文档生成、
   打包五项自检、525 条单测 —— 风险靠机制控制，不是靠文件短。

### 结论

**暂不做"把 660 行旧界面搬到 `gui_legacy_view.py`"**：收益（主文件降到 ~1,670 行）
不足以抵消 import/边界白名单/打包 spec 的改动风险，且旧界面只是回退路径。
若将来彻底废弃 `BRC_UI_LEGACY` 回退，届时整块删除比搬运更划算。

## 3. 性能优化（零行为变化）

1. **状态栏脏检查**（`_set_text`）：`_poll` 每 80ms 刷新 3 个 Label，
   帧数/百分比常几十秒不变，但仍走 Tk `configure` + 重绘。现在文字相同则跳过。
   「预计完成」那行按秒变化，照常更新。
2. **批量日志时间戳**：`_flush_log` 一次 drain 可能几百行，原先每行调一次
   `time.strftime`；改为同批共用一个时间戳（本来就是同一瞬间产生）。

## 4. 验证

- 删除 13 处 + 两项优化后：**525 条单测**通过（2 个 ERROR 是本机无 tkinter 的基线问题）
- `tools/check_boundaries.py` 无违规；`python -m py_compile` 全通过

## 5. 后续建议（不做，记录备查）

- 若要彻底瘦身：先决定废弃 `BRC_UI_LEGACY` 回退，届时一次性删除旧界面 ~660 行
- 若担心心跳假死复发：给 `_poll` 加一次/小时的轻量日志，便于无人值守时发现假死
- 若做真正模块化：优先把 `guimodel/` 的纯逻辑继续下沉（它已有 1,360 条单测），
  而不是拆界面文件
