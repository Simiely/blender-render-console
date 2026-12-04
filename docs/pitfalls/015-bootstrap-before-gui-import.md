---
id: docs.pitfalls.015-bootstrap-before-gui-import
title: "main.py 必须先自举再 import gui"
summary: "先 import gui 会连带 import tkinter，本机没有 tkinter，永远轮不到 tkboot 自举。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: crash
scope: project:blender-render-console
topics: ["tkinter", "packaging", "python"]
symptom: "源码启动界面直接 ModuleNotFoundError: No module named 'tkinter'，sidecar 没被带上。"
cause: "import brconsole.gui 触发 tkinter 导入；宿主 Python 不含 tkinter，异常发生在 tkboot 运行之前。"
detect: "在干净环境执行 python main.py，看 traceback 是否卡在 import tkinter；静态检查入口 import 顺序。"
avoid: "入口第一段逻辑先调 tkboot.apply_frozen_env()/自举，再 import GUI 模块；GUI 入口统一遵守。"
recover: "1) 调整 import 顺序；2) 用源码方式启动验证；3) 打包后再验一次。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#15"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# main.py 必须先自举再 import gui

## 症状

源码启动界面直接 ModuleNotFoundError: No module named 'tkinter'，sidecar 没被带上。

## 根因

import brconsole.gui 触发 tkinter 导入；宿主 Python 不含 tkinter，异常发生在 tkboot 运行之前。

## 判据

在干净环境执行 python main.py，看 traceback 是否卡在 import tkinter；静态检查入口 import 顺序。

## 避免

入口第一段逻辑先调 tkboot.apply_frozen_env()/自举，再 import GUI 模块；GUI 入口统一遵守。

## 恢复

1) 调整 import 顺序；2) 用源码方式启动验证；3) 打包后再验一次。

## 证据

- 仓库实测：`main.py`
- 仓库实测：`min_gui.py`
- 仓库实测：`brconsole/tkboot.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`import brconsole.gui` 会连带 `import tkinter`，本机 Python 没有它 —— 顺序反了就是 `ModuleNotFoundError`，永远轮不到 `tkboot` 去带 sidecar 重启。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.015-bootstrap-before-gui-import": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`crash`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0022]]
