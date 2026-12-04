---
id: docs.pitfalls.003-first-frame-eta-baseline
title: "首帧必须从 ETA 基线里剔除"
summary: "首帧含 shader/kernel 编译预热，计入均值会让 ETA 虚高几十倍。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["rendering", "observability"]
symptom: "刚开始渲染时 ETA 显示几十分钟，第二帧后突然掉到几分钟，用户以为估算坏了。"
cause: "首帧要编译 shader、加载 kernel、上传贴图；EEVEE 实测首帧 10.25s，后续帧接近瞬时，把首帧当样本会污染基线。"
detect: "打印每帧耗时：首帧显著高于后续帧（数倍以上）即应剔除；用 test_eta.py 断言首帧不进入样本。"
avoid: "eta.py 只把 frame_done 且非首帧的耗时纳入基线；日志标注「预热帧，不计入基线」。"
recover: "1) 检查 eta.py 的样本过滤；2) 重跑单测；3) 真机确认第二帧起 ETA 收敛。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#3"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 首帧必须从 ETA 基线里剔除

## 症状

刚开始渲染时 ETA 显示几十分钟，第二帧后突然掉到几分钟，用户以为估算坏了。

## 根因

首帧要编译 shader、加载 kernel、上传贴图；EEVEE 实测首帧 10.25s，后续帧接近瞬时，把首帧当样本会污染基线。

## 判据

打印每帧耗时：首帧显著高于后续帧（数倍以上）即应剔除；用 test_eta.py 断言首帧不进入样本。

## 避免

eta.py 只把 frame_done 且非首帧的耗时纳入基线；日志标注「预热帧，不计入基线」。

## 恢复

1) 检查 eta.py 的样本过滤；2) 重跑单测；3) 真机确认第二帧起 ETA 收敛。

## 证据

- 仓库记录：`probes/probe_eevee.log`
- 仓库实测：`brconsole/eta.py`
- 仓库实测：`tests/test_eta.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

首帧包含 shader / kernel 编译预热——实测 EEVEE 首帧 10.25s 而后续帧近乎瞬时，不剔除会让 ETA 虚高几十倍。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.003-first-frame-eta-baseline": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0093]]
