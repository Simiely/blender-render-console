---
id: docs.pitfalls.063-frozen-apply-env-before-tkinter
title: "frozen 下 import tkinter 之前必须先挂 _brc"
summary: "新 GUI 入口把 apply_frozen_env 写在 import tkinter 之后，打包后直接 ModuleNotFoundError。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: crash
scope: general
topics: ["packaging", "tkinter", "python"]
symptom: "源码方式正常，exe 启动报 No module named 'tkinter'。"
cause: "exe 内 Python 没有 tkinter，tcl/tk 是 _MEIPASS/_brc 数据文件，必须先挂 sys.path/TCL_LIBRARY 再 import。"
detect: "在打包环境启动入口；或在源码里模拟 frozen 检查 import 顺序。"
avoid: "任何 GUI 入口第一行逻辑先 apply_frozen_env()，之后才 import tkinter；入口清单统一检查。"
recover: "1) 调整顺序；2) 打包重试；3) 真窗口启动验证。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#63"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# frozen 下 import tkinter 之前必须先挂 _brc

## 症状

源码方式正常，exe 启动报 No module named 'tkinter'。

## 根因

exe 内 Python 没有 tkinter，tcl/tk 是 _MEIPASS/_brc 数据文件，必须先挂 sys.path/TCL_LIBRARY 再 import。

## 判据

在打包环境启动入口；或在源码里模拟 frozen 检查 import 顺序。

## 避免

任何 GUI 入口第一行逻辑先 apply_frozen_env()，之后才 import tkinter；入口清单统一检查。

## 恢复

1) 调整顺序；2) 打包重试；3) 真窗口启动验证。

## 证据

- 仓库实测：`brconsole/tkboot.py`
- 仓库实测：`main.py`
- 仓库实测：`min_gui.py`
- 外部文档：<https://pyinstaller.org/en/v6.22.0/spec-files.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

新 GUI 入口（`min_gui.py`）把
`tkboot.apply_frozen_env()` 写在 `import tkinter` 之后，源码方式正常、打包成 exe 直接
`ModuleNotFoundError: No module named 'tkinter'`。exe 内的 Python 和宿主一样没有 tkinter，
tcl/tk 是 `_MEIPASS/_brc` 里的数据文件，必须先挂回 `sys.path` / `TCL_LIBRARY` 再 import。
`main.py` 一直是对的，新入口抄漏了顺序。判据：**任何 GUI 入口的第一行逻辑是
`apply_frozen_env()`，之后才允许 import tkinter**。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.063-frozen-apply-env-before-tkinter": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`crash`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0022]]
