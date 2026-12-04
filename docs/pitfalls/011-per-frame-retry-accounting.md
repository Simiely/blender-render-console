---
id: docs.pitfalls.011-per-frame-retry-accounting
title: "单帧重试额度只能在收到该帧 frame_start 时 +1"
summary: "每轮给所有待渲染帧 +1 会让没轮到的帧被扣光额度，崩溃续跑直接失效。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["process", "persistence"]
symptom: "崩在第 3 帧后重启，第 4 帧及以后被标记为放弃，明明一次都没尝试过。"
cause: "额度预扣模型把「本轮没轮到的帧」也算作尝试；正确模型是收到该帧 frame_start 才记一次，并立即落盘。"
detect: "构造 6 帧任务、在第 3 帧强杀，重启后检查第 4 帧的 attempts 是否仍为 0。"
avoid: "只在 frame_start 时 note_attempt(+1) 并持久化；不要按轮次批量加。"
recover: "1) 修记账点；2) 用 test_core.py 的崩溃续跑用例回归；3) 真机强杀验证剩余帧额度。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#11"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 单帧重试额度只能在收到该帧 frame_start 时 +1

## 症状

崩在第 3 帧后重启，第 4 帧及以后被标记为放弃，明明一次都没尝试过。

## 根因

额度预扣模型把「本轮没轮到的帧」也算作尝试；正确模型是收到该帧 frame_start 才记一次，并立即落盘。

## 判据

构造 6 帧任务、在第 3 帧强杀，重启后检查第 4 帧的 attempts 是否仍为 0。

## 避免

只在 frame_start 时 note_attempt(+1) 并持久化；不要按轮次批量加。

## 恢复

1) 修记账点；2) 用 test_core.py 的崩溃续跑用例回归；3) 真机强杀验证剩余帧额度。

## 证据

- 仓库实测：`brconsole/core.py`
- 仓库实测：`brconsole/state.py`
- 仓库实测：`tests/test_core.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

早先的做法是"每轮开始时给所有待渲染帧 +1"，结果崩在第 3 帧时，压根没轮到的第 4 帧也被扣光额度直接放弃——崩溃续跑直接失效。额度还要立刻落盘，否则崩了之后永远耗不尽、无限重启。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.011-per-frame-retry-accounting": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0103]]
