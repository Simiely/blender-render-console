---
id: docs.pitfalls.071-windowed-crashlog-hooks
title: "windowed 打包后任何「打印异常」都等于人间蒸发"
summary: "Tk 回调/线程/未捕获异常默认走 stderr，windowed 没有控制台，用户只看到点了没反应。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: general
topics: ["packaging", "observability", "windows"]
symptom: "点按钮没反应；没有日志、没有弹窗，任务管理器里进程正常。"
cause: "windowed 模式 stderr 不存在；三处默认异常出口都写往 stderr。"
detect: "在打包版触发回调异常，检查程序目录是否产生 crash-*.log；没有即命中。"
avoid: "Tk.report_callback_exception / threading.excepthook / sys.excepthook 全部挂钩子落盘；钩子本身绝不抛异常；文件名净化 kind。"
recover: "1) 补钩子；2) 打包触发异常验证 crash 日志；3) 界面日志面板补一行。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#71"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# windowed 打包后任何「打印异常」都等于人间蒸发

## 症状

点按钮没反应；没有日志、没有弹窗，任务管理器里进程正常。

## 根因

windowed 模式 stderr 不存在；三处默认异常出口都写往 stderr。

## 判据

在打包版触发回调异常，检查程序目录是否产生 crash-*.log；没有即命中。

## 避免

Tk.report_callback_exception / threading.excepthook / sys.excepthook 全部挂钩子落盘；钩子本身绝不抛异常；文件名净化 kind。

## 恢复

1) 补钩子；2) 打包触发异常验证 crash 日志；3) 界面日志面板补一行。

## 证据

- 仓库实测：`brconsole/crashlog.py`
- 仓库实测：`tests/test_crashlog.py`
- 外部文档：<https://pyinstaller.org/en/v6.14.0/common-issues-and-pitfalls.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

tkinter 的
按钮/下拉回调异常默认走 `Tk.report_callback_exception` → `print` 到 stderr；
PyInstaller `--windowed` 下没有控制台，异常就此消失，用户看到的是"点了没反应"。
线程异常（`threading.excepthook`）与未捕获异常（`sys.excepthook`）同理。
修法（v0.14.0）：三处全挂钩子 → `crashlog.record()` 落盘到程序目录
`blender-render-console/crash-*.log`，界面已建好时再往日志面板补一行；
**钩子本身绝不抛异常**（它是最后一道防线），文件名要净化 kind 防止带出目录。
判据：**凡是"只写 stderr"的诊断代码，在 windowed 打包版等于没写**；
排查"点了没反应"先看程序目录有没有 crash-*.log。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.071-windowed-crashlog-hooks": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0118]]
