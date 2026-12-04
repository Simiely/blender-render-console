---
id: docs.pitfalls.077-ui-state-machine-wiring
title: "有 UI 有数据结构不等于功能接通，查开关变量有没有被置真"
summary: "队列能增删排序、推进逻辑也写好了，但 _queue_active 从未置 True，队列只是备忘录。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["gui", "architecture", "process"]
symptom: "渲染完的工程状态永远停在「待跑」，用户以为没渲过又读一遍配置。"
cause: "状态机的 if self._flag 分支齐全，但没有入口把 flag 置真；按钮 command 也没接真实入口。"
detect: "对每个 if self._flag，grep `_flag = True` 找赋值点；找不到即未接线。"
avoid: "UI 按钮要指向真实入口；状态机要有明确触发点；测试断言行为而不是结构存在。"
recover: "1) 补入口与赋值；2) 加端到端队列用例；3) 真机跑两项队列核对状态。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#77"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 有 UI 有数据结构不等于功能接通，查开关变量有没有被置真

## 症状

渲染完的工程状态永远停在「待跑」，用户以为没渲过又读一遍配置。

## 根因

状态机的 if self._flag 分支齐全，但没有入口把 flag 置真；按钮 command 也没接真实入口。

## 判据

对每个 if self._flag，grep `_flag = True` 找赋值点；找不到即未接线。

## 避免

UI 按钮要指向真实入口；状态机要有明确触发点；测试断言行为而不是结构存在。

## 恢复

1) 补入口与赋值；2) 加端到端队列用例；3) 真机跑两项队列核对状态。

## 证据

- 仓库实测：`brconsole/gui_app.py`
- 仓库实测：`brconsole/guimodel/events.py`
- 仓库实测：`tests/test_gui_model.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

v0.20.0 发现
渲染队列能添加/复制/移除/排序，`_run_next_queue_item`/`_queue_step`/`_queue_finished`
这一整套推进逻辑也写好了，但 **`_queue_active` 从来没被设为 True、`_queue_plan`
从来没被赋值**，UI 上也没有「跑队列」按钮 —— 队列只是备忘录。
用户侧的体现是"渲染完的工程状态永远停在待跑"，进而以为没渲过、又读了一遍配置。
判据：**任何 `if self._flag` 的状态机，都要能指出"谁把它置真"**；
grep `_flag = True` 找不到赋值点，就是没接线（同坑 35「开关不通电」）。
另一条：UI 有了按钮 ≠ 功能完成，还要确认按钮的 command 指向真实入口。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.077-ui-state-machine-wiring": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0121]]
