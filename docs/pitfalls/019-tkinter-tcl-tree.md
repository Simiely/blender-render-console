---
id: docs.pitfalls.019-tkinter-tcl-tree
title: "exe 里带 tkinter 要整棵 tcl 目录"
summary: "只带 tcl8.6/tk8.6 会缺 dde1.4/reg1.3/tcl8，Tk 初始化中途报错。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: crash
scope: general
topics: ["packaging", "tkinter", "windows"]
symptom: "打包后启动界面失败，报 Tcl 初始化错误或 version conflict；源码方式正常。"
cause: "Tcl 的 auto_path 是 [file dirname $tcl_library]，还需要同级 dde1.4/reg1.3/tcl8；另外系统里其他软件设置的 TCL_LIBRARY 会冲突。"
detect: "在干净环境（无 TCL_LIBRARY）启动 exe；检查 _brc 下 tcl 目录结构是否完整。"
avoid: "整棵 tcl 目录随包；运行时赋值覆盖 TCL_LIBRARY，并用 os.add_dll_directory + sys.path 挂 _brc/DLLs。"
recover: "1) 补全 tcl 目录；2) 覆盖 TCL_LIBRARY；3) 打包自检并真窗口截图。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#19"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# exe 里带 tkinter 要整棵 tcl 目录

## 症状

打包后启动界面失败，报 Tcl 初始化错误或 version conflict；源码方式正常。

## 根因

Tcl 的 auto_path 是 [file dirname $tcl_library]，还需要同级 dde1.4/reg1.3/tcl8；另外系统里其他软件设置的 TCL_LIBRARY 会冲突。

## 判据

在干净环境（无 TCL_LIBRARY）启动 exe；检查 _brc 下 tcl 目录结构是否完整。

## 避免

整棵 tcl 目录随包；运行时赋值覆盖 TCL_LIBRARY，并用 os.add_dll_directory + sys.path 挂 _brc/DLLs。

## 恢复

1) 补全 tcl 目录；2) 覆盖 TCL_LIBRARY；3) 打包自检并真窗口截图。

## 证据

- 仓库实测：`tools/build_exe.py`
- 仓库实测：`brconsole/tkboot.py`
- 外部文档：<https://docs.python.org/3/library/tkinter.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

只带 `tcl8.6`/`tk8.6` 会缺 `dde1.4`/`reg1.3`/`tcl8`（Tcl 的 `auto_path` 是 `[file dirname $tcl_library]`），Tk 会在初始化中途报错。另外**必须赋值覆盖 `TCL_LIBRARY`**（本机系统里另有一个软件设的 Tcl 8.6.12，沿用就 `version conflict`），并用 `os.add_dll_directory` + `sys.path` 挂上 `_brc/DLLs`。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.019-tkinter-tcl-tree": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`crash`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0116]]
