---
id: docs.pitfalls.065-tkinter-after-heartbeat-finally
title: "tkinter after 心跳里任何异常都会让界面永久假死"
summary: "_poll 中途抛异常就到不了最后的 after，界面冻结而后台继续渲染落盘。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: general
topics: ["tkinter", "gui", "observability"]
symptom: "日志/状态栏停在同一时刻，磁盘却持续产出；用户报「日志没输出」。"
cause: "心跳链的最后一句 after 没有放在 finally；事件处理/写日志/刷新任一处异常即断链。"
detect: "对账日志最后时间与磁盘产物时间；在 _handle 注入异常看心跳是否继续。"
avoid: "事件逐条兜异常、三段各自兜、after 放 finally；一次性回调链走统一 _queue_step。"
recover: "1) 改 finally；2) 注入异常回归；3) 真机长跑对账。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#65"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# tkinter after 心跳里任何异常都会让界面永久假死

## 症状

日志/状态栏停在同一时刻，磁盘却持续产出；用户报「日志没输出」。

## 根因

心跳链的最后一句 after 没有放在 finally；事件处理/写日志/刷新任一处异常即断链。

## 判据

对账日志最后时间与磁盘产物时间；在 _handle 注入异常看心跳是否继续。

## 避免

事件逐条兜异常、三段各自兜、after 放 finally；一次性回调链走统一 _queue_step。

## 恢复

1) 改 finally；2) 注入异常回归；3) 真机长跑对账。

## 证据

- 仓库实测：`brconsole/gui_app.py`
- 仓库实测：`brconsole/ui_main.py`
- 外部文档：<https://docs.python.org/3/library/tkinter.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

UI v2 的 `_poll` 原来是 `try: while: get/ handle except queue.Empty: pass` 再
`_flush_log()`、`_refresh()`、最后 `after(POLL_MS, _poll)`。只要 `_handle` / 写日志 /
刷状态任一处抛异常，最后那句 `after` 就永远到不了 —— 渲染线程继续跑、PNG 继续落盘、
断点继续写，但日志和状态栏冻结在异常那一刻。真机证据：界面停在 14:29:50 的帧 2/97，
磁盘 14:34 已写完 97 张、断点 97/97 —— **用户报"日志没输出"，其实是界面死了**。
同类：一次性 `after` 回调（`_run_next_queue_item` / `_queue_finished` / `_adopt_pending`）
抛异常会静默断链（队列停在中途、自动续跑没发生）。修复：事件逐条兜异常、三段各自兜、
`after` 放进 `finally`；异常用 `_ui_error` 写日志（同类 30 秒只报一次，防刷屏），
推进链统一走 `_queue_step`。判据：**UI 心跳/链式回调的 `after` 必须在 `finally` 里，
否则一次偶发异常就是永久假死；排查"界面不动"先对账日志时间 vs 磁盘产物时间**。
另：GUI 层无单测覆盖，源码环境无 tkinter，这类缺陷只能靠真机走查 + AST 静态核对发现。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.065-tkinter-after-heartbeat-finally": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0073]]
