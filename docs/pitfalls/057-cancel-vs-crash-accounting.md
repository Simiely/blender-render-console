---
id: docs.pitfalls.057-cancel-vs-crash-accounting
title: "用户主动停止和真的失败必须分开记账"
summary: "取消时那一帧没渲完却扣掉尝试额度，连停 3 次后该帧被跳过，还归因到工程/显存。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["process", "persistence"]
symptom: "续跑少渲一帧，末尾报「有帧一直失败 · 放弃 1」，但该帧从没真正跑完过。"
cause: "frame_start 即 note_attempt(+1)（崩溃必续的前提），但取消不是崩溃，额度需要回收。"
detect: "同一帧上连续取消 3 次，检查 attempts 是否被耗尽；真崩溃则应保留。"
avoid: "JobState.rollback_attempt() + _inflight_frame，只在 _cancel 已置位时回收；真崩溃保留。"
recover: "1) 补回收逻辑；2) 用 test_core.py 的取消/崩溃对照用例回归；3) 真机停止再续跑核对帧数。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#57"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 用户主动停止和真的失败必须分开记账

## 症状

续跑少渲一帧，末尾报「有帧一直失败 · 放弃 1」，但该帧从没真正跑完过。

## 根因

frame_start 即 note_attempt(+1)（崩溃必续的前提），但取消不是崩溃，额度需要回收。

## 判据

同一帧上连续取消 3 次，检查 attempts 是否被耗尽；真崩溃则应保留。

## 避免

JobState.rollback_attempt() + _inflight_frame，只在 _cancel 已置位时回收；真崩溃保留。

## 恢复

1) 补回收逻辑；2) 用 test_core.py 的取消/崩溃对照用例回归；3) 真机停止再续跑核对帧数。

## 证据

- 仓库实测：`brconsole/core.py`
- 仓库实测：`brconsole/state.py`
- 仓库实测：`tests/test_core.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`frame_start` 时就 `note_attempt(+1)` 并落盘，是"崩溃必续"的前提（进程被强杀时根本没机会补记）。但**取消不是崩溃** —— 用户点停止时那一帧往往一秒都没渲完，额度却扣掉了。不退的话，单帧尝试=3 时在同一帧上连停 3 次，该帧直接 `exhausted`，续跑**跳过它**，末尾报「有帧一直失败 · 放弃 1」：少渲一帧，还把原因归到工程/显存身上（最难查的那种错误归因）。
修法：`JobState.rollback_attempt()` + `RenderJob._inflight_frame`（`frame_start` 置、`frame_done`/`frame_error` 清、每轮 `_run_once` 开头清），**只在 `_cancel` 已置位时**回收（Ctrl+C 同样算）。
⚠️ 真崩溃那条路必须**保留**这次尝试，否则一个每次必崩的帧会被无限重试 —— 判断标准就一句：**这次尝试是被我们的取消杀掉的，还是它自己崩的**。给"回收额度"这类宽容逻辑加条件时，永远先问"它会不会把死循环重新打开"。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.057-cancel-vs-crash-accounting": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0103]]
