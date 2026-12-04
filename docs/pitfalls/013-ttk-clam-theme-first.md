---
id: docs.pitfalls.013-ttk-clam-theme-first
title: "ttk 深色主题必须先切 clam"
summary: "Windows 默认 vista 主题会静默忽略背景色配置，只有部分控件变深。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: general
topics: ["tkinter", "gui"]
symptom: "日志区变深了，输入框和下拉却仍是白色；配置代码看起来完全正常。"
cause: "vista 主题由系统原生绘制，style.configure 的 background 等选项被忽略；clam 才接受完整配色。"
detect: "设置颜色后用 style.lookup('TEntry','fieldbackground') 读回实际值，与期望值比对。"
avoid: "应用主题前先 style.theme_use('clam')；下拉列表另设 *TCombobox*Listbox.background。"
recover: "1) 切 clam；2) 读回关键选项；3) 真窗口截图核对配色。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#13"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# ttk 深色主题必须先切 clam

## 症状

日志区变深了，输入框和下拉却仍是白色；配置代码看起来完全正常。

## 根因

vista 主题由系统原生绘制，style.configure 的 background 等选项被忽略；clam 才接受完整配色。

## 判据

设置颜色后用 style.lookup('TEntry','fieldbackground') 读回实际值，与期望值比对。

## 避免

应用主题前先 style.theme_use('clam')；下拉列表另设 *TCombobox*Listbox.background。

## 恢复

1) 切 clam；2) 读回关键选项；3) 真窗口截图核对配色。

## 证据

- 仓库实测：`brconsole/theme.py`
- 仓库实测：`tests/test_theme.py`
- 外部文档：<https://docs.python.org/3/library/tkinter.ttk.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

Windows 上默认主题是 `vista`（系统原生绘制），`style.configure(background=...)` 被**静默忽略** —— 只有日志区变深、输入框还是白的。配色集中在 `theme.py`，改完用 `style.lookup("TEntry","fieldbackground")` 读回实际值确认。下拉列表是 Tk 原生 Listbox，要走 `root.option_add("*TCombobox*Listbox.background", ...)`。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.013-ttk-clam-theme-first": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0112]]
