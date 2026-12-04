---
id: docs.pitfalls.038-failure-vs-crash-retry
title: "失败与崩溃不能共用同一套自动重试策略"
summary: "判据是进程有没有活着报出结果，不是成功还是失败；否则必败任务每次登录白跑。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["process", "persistence"]
symptom: "场景没有相机这类注定失败的任务，每次开机都自动重跑一遍。"
cause: "把「失败」也当成「崩溃」保留 autoresume=True，没有区分进程是否活着报告结果。"
detect: "构造一个必失败任务，正常结束后检查存档 autoresume 与 auto_reason；仍为 True 即命中。"
avoid: "活着的进程写出失败/取消 → 撤销自动续跑并记原因；只有强杀/掉电才保留。判据收在 guimodel.settle_task_action()。"
recover: "1) 修结算逻辑；2) 用 test_gui_model.py 覆盖；3) 真机跑必失败任务后重启观察。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#38"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 失败与崩溃不能共用同一套自动重试策略

## 症状

场景没有相机这类注定失败的任务，每次开机都自动重跑一遍。

## 根因

把「失败」也当成「崩溃」保留 autoresume=True，没有区分进程是否活着报告结果。

## 判据

构造一个必失败任务，正常结束后检查存档 autoresume 与 auto_reason；仍为 True 即命中。

## 避免

活着的进程写出失败/取消 → 撤销自动续跑并记原因；只有强杀/掉电才保留。判据收在 guimodel.settle_task_action()。

## 恢复

1) 修结算逻辑；2) 用 test_gui_model.py 覆盖；3) 真机跑必失败任务后重启观察。

## 证据

- 仓库实测：`brconsole/guimodel/events.py`
- 仓库实测：`tests/test_gui_model.py`
- 仓库实测：`tools/smoke_real_blender.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

判据是「进程有没有**活着**把结果报出来」，而不是「成功还是失败」。被强杀/掉电 → 压根没代码执行 → `autoresume` 保持 True → 开机续跑；而被取消 / 重试额度耗尽 / 抛异常都是**活着的进程**写出来的结果 → 撤掉自动续跑（断点保留）并把 **原因**记进存档（`auto_reason`），否则一个注定失败的任务（如场景里没有相机）会每次登录都白跑一遍。这段判据放在 `guimodel.settle_task_action()`（不碰 tkinter）就是为了能被单测钉住。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.038-failure-vs-crash-retry": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0104]]
