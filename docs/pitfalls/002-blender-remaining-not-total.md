---
id: docs.pitfalls.002-blender-remaining-not-total
title: "Blender 自带的 Remaining 是帧内剩余，不是队列总剩余"
summary: "把 sample 行上的 Remaining 当成总 ETA，会给出严重偏小的剩余时间。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: version:5.2
topics: ["blender", "observability"]
symptom: "界面 ETA 只有几秒，实际还要几十分钟；越到后面偏差越明显。"
cause: "5.2 的 Remaining 挂在当前帧的 sample 行上（如 Fra: 4 | Remaining: 00:00.04 | Sample 1/24），描述的是本帧剩余，不是整个任务队列。"
detect: "渲染 3 帧以上，比较 Remaining 与「剩余帧数 × 单帧耗时」；两者数量级不一致即命中。"
avoid: "总 ETA 由 eta.py 自算（已完成帧耗时 + 剩余帧数），不读 Blender 的 Remaining。"
recover: "1) 检查 eta.py 是否误用了 Remaining；2) 用 test_eta.py 的多样本用例回归；3) 真机看 ETA 是否随帧数线性下降。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#2"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# Blender 自带的 Remaining 是帧内剩余，不是队列总剩余

## 症状

界面 ETA 只有几秒，实际还要几十分钟；越到后面偏差越明显。

## 根因

5.2 的 Remaining 挂在当前帧的 sample 行上（如 Fra: 4 | Remaining: 00:00.04 | Sample 1/24），描述的是本帧剩余，不是整个任务队列。

## 判据

渲染 3 帧以上，比较 Remaining 与「剩余帧数 × 单帧耗时」；两者数量级不一致即命中。

## 避免

总 ETA 由 eta.py 自算（已完成帧耗时 + 剩余帧数），不读 Blender 的 Remaining。

## 恢复

1) 检查 eta.py 是否误用了 Remaining；2) 用 test_eta.py 的多样本用例回归；3) 真机看 ETA 是否随帧数线性下降。

## 证据

- 仓库记录：`probes/probe_cycles.log`
- 仓库实测：`brconsole/eta.py`
- 仓库实测：`tests/test_eta.py`
- 外部文档：<https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

5.2 里它挂在 sample 行上，表示**当前帧内**的剩余时间（实测 `Fra: 4 | Remaining: 00:00.04 | Sample 1/24`），不是整个队列的总剩余。总 ETA 必须自己算。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.002-blender-remaining-not-total": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0091]]
