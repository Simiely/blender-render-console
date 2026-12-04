---
id: docs.pitfalls.004-flush-stdout-lines
title: "驱动脚本的每个输出行都要 flush"
summary: "-b 模式 stdout 不是行缓冲，不 flush 会让界面看起来永远卡在第一帧。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["python", "process", "observability"]
symptom: "Blender 已经在渲后续帧，界面日志与进度却停在第 1 帧，直到进程结束才一次性刷出。"
cause: "无头进程的 stdout 被块缓冲；驱动脚本 print 后没有 flush，数据留在用户态缓冲区。"
detect: "渲染 5 帧以上，观察事件时间戳是否随帧推进；若全部集中在结束时即命中。"
avoid: "driver 每个输出行后 sys.stdout.flush()；读取端用无缓冲/分块读配合。"
recover: "1) 在 driver 输出处补 flush；2) 跑 tools/probe_driver.py 看事件是否实时；3) 真机确认日志逐帧出现。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#4"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 驱动脚本的每个输出行都要 flush

## 症状

Blender 已经在渲后续帧，界面日志与进度却停在第 1 帧，直到进程结束才一次性刷出。

## 根因

无头进程的 stdout 被块缓冲；驱动脚本 print 后没有 flush，数据留在用户态缓冲区。

## 判据

渲染 5 帧以上，观察事件时间戳是否随帧推进；若全部集中在结束时即命中。

## 避免

driver 每个输出行后 sys.stdout.flush()；读取端用无缓冲/分块读配合。

## 恢复

1) 在 driver 输出处补 flush；2) 跑 tools/probe_driver.py 看事件是否实时；3) 真机确认日志逐帧出现。

## 证据

- 仓库实测：`brconsole/driver.py`
- 仓库实测：`tools/probe_driver.py`
- 仓库实测：`brconsole/core.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`-b` 模式下 stdout 不是行缓冲，不 flush 会被块缓冲吞住，界面看起来永远卡在第一帧。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.004-flush-stdout-lines": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0092]]
