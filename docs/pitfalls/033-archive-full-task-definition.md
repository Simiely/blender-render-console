---
id: docs.pitfalls.033-archive-full-task-definition
title: "存档要存能重建任务的全部东西，而不是 JobConfig"
summary: "blender_exe、分辨率百分比、重试参数不在 JobConfig 里，漏存会让开机任务按默认值跑。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["persistence", "architecture"]
symptom: "开机续跑时 Blender 路径/分辨率/重试次数与原来不一致，任务行为悄悄变了。"
cause: "存档只序列化 JobConfig，而重建 RenderJob 还需要 JobConfig 之外的字段。"
detect: "对比 taskstore 存档字段与 RenderJob 构造参数；缺项即命中。"
avoid: "taskstore 存 JobConfig.to_dict() 加 blender_exe；JOB_CONFIG_FIELDS 同步，并用实例属性核对测试防漏。"
recover: "1) 补字段；2) 加往返测试；3) 真机强杀后重启核对任务参数。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#33"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 存档要存能重建任务的全部东西，而不是 JobConfig

## 症状

开机续跑时 Blender 路径/分辨率/重试次数与原来不一致，任务行为悄悄变了。

## 根因

存档只序列化 JobConfig，而重建 RenderJob 还需要 JobConfig 之外的字段。

## 判据

对比 taskstore 存档字段与 RenderJob 构造参数；缺项即命中。

## 避免

taskstore 存 JobConfig.to_dict() 加 blender_exe；JOB_CONFIG_FIELDS 同步，并用实例属性核对测试防漏。

## 恢复

1) 补字段；2) 加往返测试；3) 真机强杀后重启核对任务参数。

## 证据

- 仓库实测：`brconsole/taskstore.py`
- 仓库实测：`brconsole/core.py`
- 仓库实测：`tests/test_taskstore.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`blender_exe` **不在 `JobConfig` 里**（它是 `RenderJob` 的构造参数），`resolution_percentage` / `max_frame_attempts` / `max_no_progress_rounds` 也不在断点文件里 —— 漏了任何一个，开机后重建出来的任务都会"缺胳膊少腿地按默认值跑"。所以 `taskstore` 存的是 `JobConfig.to_dict()` **加** `blender_exe`；`JOB_CONFIG_FIELDS` 加参数时必须同步，`test_core.py` 里有一条**对着实例属性核对**的测试专门防漏。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.033-archive-full-task-definition": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0105]]
