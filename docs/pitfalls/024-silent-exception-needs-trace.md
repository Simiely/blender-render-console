---
id: docs.pitfalls.024-silent-exception-needs-trace
title: "静默吞异常的地方必须留痕"
summary: "except Exception: pass 会把编码错误一起吞掉，渲染失败时一个字都没有。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["observability", "python"]
symptom: "进程返回 1，日志为空，完全看不出失败原因。"
cause: "回调里的异常被裸 except 吞掉；首个异常发生在回调层，外层只看到退出码。"
detect: "构造一个必抛异常的回调，观察是否有任何日志/字段记录。"
avoid: "首次回调异常写入 result['reporter_error']；CLI 失败时兜底再打印一次；禁止裸 pass。"
recover: "1) 加留痕字段；2) 用 test_core.py 回归；3) 真机制造失败确认日志可见。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#24"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 静默吞异常的地方必须留痕

## 症状

进程返回 1，日志为空，完全看不出失败原因。

## 根因

回调里的异常被裸 except 吞掉；首个异常发生在回调层，外层只看到退出码。

## 判据

构造一个必抛异常的回调，观察是否有任何日志/字段记录。

## 避免

首次回调异常写入 result['reporter_error']；CLI 失败时兜底再打印一次；禁止裸 pass。

## 恢复

1) 加留痕字段；2) 用 test_core.py 回归；3) 真机制造失败确认日志可见。

## 证据

- 仓库实测：`brconsole/core.py`
- 仓库实测：`brconsole/cli.py`
- 仓库实测：`tests/test_core.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`core.emit()` 曾写 `except Exception: pass`，把上面那个编码异常一起吞了，导致渲染失败时**一个字的错误信息都没有、进程只返回 1**，非常难查。现在首次回调异常会记进 `result["reporter_error"]`，CLI 在失败时兜底再打一次。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.024-silent-exception-needs-trace": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0029]]
