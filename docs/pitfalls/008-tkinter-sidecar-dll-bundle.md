---
id: docs.pitfalls.008-tkinter-sidecar-dll-bundle
title: "tkinter sidecar 的 DLL 必须整包收"
summary: "少收一个依赖 DLL 就报 DLL load failed；_tkinter.pyd 的下划线不能当根级二进制判据。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: crash
scope: project:blender-render-console
topics: ["tkinter", "packaging", "windows"]
symptom: "源码启动界面时报 DLL load failed（常见缺 zlib1.dll），或自举后仍找不到 _tkinter。"
cause: "tcl86t.dll 依赖 zlib1.dll 等同目录 DLL；_tkinter.pyd 文件名自带下划线，若用「含下划线」过滤根级二进制会被误判。"
detect: "对 sidecar 目录跑依赖检查/实际 import tkinter；缺文件时立即报错。"
avoid: "build_tkinter.py 整包收集 tcl/tk 运行时 DLL；根级二进制按扩展名与目录判定，不按文件名是否含下划线。"
recover: "1) 重跑 tools/build_tkinter.py；2) 用 Dependency Walker 或实际启动验证；3) 打包后跑自检。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#8"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# tkinter sidecar 的 DLL 必须整包收

## 症状

源码启动界面时报 DLL load failed（常见缺 zlib1.dll），或自举后仍找不到 _tkinter。

## 根因

tcl86t.dll 依赖 zlib1.dll 等同目录 DLL；_tkinter.pyd 文件名自带下划线，若用「含下划线」过滤根级二进制会被误判。

## 判据

对 sidecar 目录跑依赖检查/实际 import tkinter；缺文件时立即报错。

## 避免

build_tkinter.py 整包收集 tcl/tk 运行时 DLL；根级二进制按扩展名与目录判定，不按文件名是否含下划线。

## 恢复

1) 重跑 tools/build_tkinter.py；2) 用 Dependency Walker 或实际启动验证；3) 打包后跑自检。

## 证据

- 仓库实测：`tools/build_tkinter.py`
- 仓库记录：`DEVELOPMENT.md`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`tcl86t.dll` 依赖 `zlib1.dll`，少一个就报 `DLL load failed`；而 `_tkinter.pyd` 文件名自带下划线，**别用"含不含下划线"判断是否根级二进制**。这两处已由 `tools/build_tkinter.py` 处理，改它之前先看 `DEVELOPMENT.md` 对应条目。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.008-tkinter-sidecar-dll-bundle": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`crash`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0116]]
