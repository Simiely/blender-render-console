---
id: docs.pitfalls.047-tkinter-dynamic-grid-rows
title: "动态增删的行必须由一处集中重排，不能拿列表长度当网格行号"
summary: "删掉中间段后 len(rows) 与已占用网格行错位，新段落进同一格，屏幕上少一行。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: general
topics: ["tkinter", "gui"]
symptom: "模型里有 3 段，界面只画得出段 1 和段 3；单测全绿。"
cause: "grid(row=len(self._seg_rows)) 假设行号连续且等于当前长度；删除后不再成立。"
detect: "断言 winfo_ismapped() 的行数与 grid_info()['row'] 序列，而不是只断言数据模型。"
avoid: "_sync_segment_ui() 按 enumerate 统一重排所有行，任何增删都走它。"
recover: "1) 收口重排函数；2) 加界面行数断言；3) 真窗口增删段核对。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#47"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 动态增删的行必须由一处集中重排，不能拿列表长度当网格行号

## 症状

模型里有 3 段，界面只画得出段 1 和段 3；单测全绿。

## 根因

grid(row=len(self._seg_rows)) 假设行号连续且等于当前长度；删除后不再成立。

## 判据

断言 winfo_ismapped() 的行数与 grid_info()['row'] 序列，而不是只断言数据模型。

## 避免

_sync_segment_ui() 按 enumerate 统一重排所有行，任何增删都走它。

## 恢复

1) 收口重排函数；2) 加界面行数断言；3) 真窗口增删段核对。

## 证据

- 仓库实测：`brconsole/ui_main.py`
- 仓库实测：`brconsole/guimodel/frames.py`
- 外部文档：<https://docs.python.org/3/library/tkinter.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

帧段列表第一版在 `_add_segment_row` 里写 `row.grid(row=len(self._seg_rows))` —— 删掉中间一段后，列表长度与"已被占用的网格行"就对不上了，接着添加的新段会**落在同一格里**：模型里明明有段 1/2/3，屏幕上只画得出段 1 和段 3（重叠的那行被盖住），而**单测全绿**（`guimodel` 里段数据完好无损）。现在位置只由 `_sync_segment_ui()` 按 `enumerate` 统一重排。教训：这类 bug 只有"数一数屏幕上到底画了几行"才发现得了 —— 断言要写成 `winfo_ismapped()` 的**行数**和 `grid_info()["row"]` 的**序列**，别只断言数据模型。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.047-tkinter-dynamic-grid-rows": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0113]]
