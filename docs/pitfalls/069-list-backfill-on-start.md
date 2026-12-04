---
id: docs.pitfalls.069-list-backfill-on-start
title: "界面列表控件必须在启动时从存档回填一次"
summary: "Treeview 只在操作后刷新，启动时显示空队列；添加一项却变成两项。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["gui", "persistence"]
symptom: "打开程序队列是空的；添加工程后旧项突然一起出现，像被自动加载。"
cause: "App.__init__ 没有调用 _queue_refresh，持久化数据一直在但不显示。"
detect: "预置 queue.json 后启动，检查列表行数；为 0 即命中。"
avoid: "_build 后 after(0, _queue_refresh)；开机认领由 try_autostart_resume 单独处理。"
recover: "1) 补启动回填；2) 加界面行数断言；3) 真机启动核对。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#69"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 界面列表控件必须在启动时从存档回填一次

## 症状

打开程序队列是空的；添加工程后旧项突然一起出现，像被自动加载。

## 根因

App.__init__ 没有调用 _queue_refresh，持久化数据一直在但不显示。

## 判据

预置 queue.json 后启动，检查列表行数；为 0 即命中。

## 避免

_build 后 after(0, _queue_refresh)；开机认领由 try_autostart_resume 单独处理。

## 恢复

1) 补启动回填；2) 加界面行数断言；3) 真机启动核对。

## 证据

- 仓库实测：`brconsole/gui_app.py`
- 仓库实测：`brconsole/queue_store.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

v2 左栏 Treeview 只在
「添加/复制/移除/推进/收尾」时 `_queue_refresh()`，`App.__init__` 里一次都没调 ——
用户打开看到空队列，添加一个工程却变成两项（旧项一直在 queue.json 里只是没显示），
被误读成"自动加载了历史任务"。修法：`_build` 后 `after(0, _queue_refresh)`。
判据：**凡是从持久化文件读的列表，启动时要有一次显式回填；"操作后才刷新"
会让用户以为数据是操作产生的**。开机自启路径另由 `try_autostart_resume` 处理，
两者不冲突（一个管显示、一个管认领）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.069-list-backfill-on-start": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
