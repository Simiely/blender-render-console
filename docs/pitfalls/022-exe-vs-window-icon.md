---
id: docs.pitfalls.022-exe-vs-window-icon
title: "exe 图标与 Tk 窗口图标是两回事"
summary: "icon= 只写 PE 资源，Tk 窗口不会继承，不调 iconbitmap 就显示默认羽毛。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["gui", "packaging"]
symptom: "exe 文件图标正确，打开后窗口标题栏/任务栏还是 Tk 默认图标。"
cause: "PE 资源与 Tk 的 wm icon 是两套机制；Tk 不会读取 exe 内嵌图标。"
detect: "真窗口截图或看任务栏图标；与 assets/app.ico 对比。"
avoid: "窗口图标另带一份数据文件（_brc/assets/app.ico），启动时 iconbitmap(gui.icon_path())。"
recover: "1) 补 iconbitmap；2) 确认数据文件随包；3) 打包后真窗口核对。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#22"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# exe 图标与 Tk 窗口图标是两回事

## 症状

exe 文件图标正确，打开后窗口标题栏/任务栏还是 Tk 默认图标。

## 根因

PE 资源与 Tk 的 wm icon 是两套机制；Tk 不会读取 exe 内嵌图标。

## 判据

真窗口截图或看任务栏图标；与 assets/app.ico 对比。

## 避免

窗口图标另带一份数据文件（_brc/assets/app.ico），启动时 iconbitmap(gui.icon_path())。

## 恢复

1) 补 iconbitmap；2) 确认数据文件随包；3) 打包后真窗口核对。

## 证据

- 仓库实测：`brconsole/gui_app.py`
- 仓库实测：`tools/build_exe.py`
- 仓库记录：`assets/app.ico`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`icon=` 写进 PE 资源只影响 exe 本身；**Tk 窗口不会继承**，不额外调 `iconbitmap` 就顶着 Tk 自带的羽毛。窗口图标要另带一份数据文件（`_brc/assets/app.ico`），由 `gui.icon_path()` 定位。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.022-exe-vs-window-icon": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0117]]
