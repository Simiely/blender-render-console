---
id: docs.pitfalls.060-module-name-stdlib-shadow
title: "新模块名不能撞标准库名"
summary: "brconsole/queue.py 遮住标准库 queue，打包后界面起不来，单测全绿。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: critical
severity: critical
silence: crash
scope: project:blender-render-console
topics: ["python", "packaging"]
symptom: "exe 双击没反应或 AttributeError: module has no attribute Queue；源码/单测正常。"
cause: "包内相对导入 from . import queue 覆盖标准库名，顶层 import queue 拿到项目模块。"
detect: "检查新模块名是否与标准库高频名冲突；打包后真启窗口/--demo。"
avoid: "避开 queue/logging/threading/json/time 等名字（本项目用 queue_store.py）；新增 GUI 控件后真起窗口截图。"
recover: "1) 重命名模块并改导入；2) 跑全量单测；3) 打包真机启动。"
applies_to: ["docs.walkthrough.audit-deadcode-r1"]
legacy_ref: "关键坑#60"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 90
confidence: high
related: []
---

# 新模块名不能撞标准库名

## 症状

exe 双击没反应或 AttributeError: module has no attribute Queue；源码/单测正常。

## 根因

包内相对导入 from . import queue 覆盖标准库名，顶层 import queue 拿到项目模块。

## 判据

检查新模块名是否与标准库高频名冲突；打包后真启窗口/--demo。

## 避免

避开 queue/logging/threading/json/time 等名字（本项目用 queue_store.py）；新增 GUI 控件后真起窗口截图。

## 恢复

1) 重命名模块并改导入；2) 跑全量单测；3) 打包真机启动。

## 证据

- 仓库实测：`brconsole/queue_store.py`
- 仓库实测：`brconsole/gui_app.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

做多工程队列时把模块命名为 `brconsole/queue.py`，而 GUI 顶部
`import queue`（标准库，用于 `queue.Queue` 事件队列）—— 打包后 `from . import queue` 把
标准库遮住，`self.q = queue.Queue()` 直接 `AttributeError`，**界面起不来**。单测全绿
（测试不构造 App），只有真启窗口/跑 `--demo` 才暴露。对策：① 新模块命名避开
`queue/logging/threading/json/time` 等标准库高频名（本项目改用 `queue_store.py`）；
② **新增 GUI 控件后必须真起一次窗口截图**，不能只靠单测 —— 这与坑 47（动态行重叠）、
坑 52（图片被 GC）、坑 59（长文案挤一行）是同一族：只有真窗口能看见的 bug。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.060-module-name-stdlib-shadow": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`critical`；静默性：`crash`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：90 天
