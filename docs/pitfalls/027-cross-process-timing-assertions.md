---
id: docs.pitfalls.027-cross-process-timing-assertions
title: "跨进程的时序断言要能证伪"
summary: "「监测到新帧就 kill」的崩溃次数实测在 5~7 浮动，断言次数等于在测调度噪声。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["testing", "process"]
symptom: "同一条冒烟用例有时通过有时失败，崩溃次数每次不同。"
cause: "kill 时序受调度影响，可能打到已退出 PID；断言依赖不可控的进程时序。"
detect: "重复跑同一用例 10 次，统计结果方差；有波动即不可作为精确断言。"
avoid: "改成 A/B 对照：同一份「连崩 6 次」启动器，5 次上限必须 0 帧产出，unlimited 必须渲完 12 帧。"
recover: "1) 重写断言为结果导向；2) 在冒烟脚本里固定 A/B；3) 多次运行确认稳定。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#27"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 跨进程的时序断言要能证伪

## 症状

同一条冒烟用例有时通过有时失败，崩溃次数每次不同。

## 根因

kill 时序受调度影响，可能打到已退出 PID；断言依赖不可控的进程时序。

## 判据

重复跑同一用例 10 次，统计结果方差；有波动即不可作为精确断言。

## 避免

改成 A/B 对照：同一份「连崩 6 次」启动器，5 次上限必须 0 帧产出，unlimited 必须渲完 12 帧。

## 恢复

1) 重写断言为结果导向；2) 在冒烟脚本里固定 A/B；3) 多次运行确认稳定。

## 证据

- 仓库实测：`tools/smoke_real_blender.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

「监测到新帧就 kill 掉 Blender 数崩溃次数」实测在 5~7 之间浮动（有一次 kill 打到了已退出的 PID）。要么把随机性消除，要么改成 A/B 对照实验（本项目：同一份"连崩 6 次"启动器，`--max-restarts 5` 必须放弃且 0 帧产出、`unlimited` 必须渲完 12 帧）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.027-cross-process-timing-assertions": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
