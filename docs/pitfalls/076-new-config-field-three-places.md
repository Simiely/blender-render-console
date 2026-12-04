---
id: docs.pitfalls.076-new-config-field-three-places
title: "新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了"
summary: "JobConfig 字段散在 __init__ 形参、JOB_CONFIG_FIELDS、from_dict 手写列表三处。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["persistence", "python"]
symptom: "重开程序后降噪设置没了；存档里其实有值，读回来是 None。"
cause: "to_dict 自动遍历字段，from_dict 是手写列表，新字段只加了一半。"
detect: "对 JobConfig 做 from_dict(to_dict()) 往返断言，逐字段比对；None 即命中。"
avoid: "加字段后固定一条往返用例；三处同步；优先消灭手写列表。"
recover: "1) 补 from_dict；2) 加往返测试；3) 真机保存重启核对。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#76"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了

## 症状

重开程序后降噪设置没了；存档里其实有值，读回来是 None。

## 根因

to_dict 自动遍历字段，from_dict 是手写列表，新字段只加了一半。

## 判据

对 JobConfig 做 from_dict(to_dict()) 往返断言，逐字段比对；None 即命中。

## 避免

加字段后固定一条往返用例；三处同步；优先消灭手写列表。

## 恢复

1) 补 from_dict；2) 加往返测试；3) 真机保存重启核对。

## 证据

- 仓库实测：`brconsole/core.py`
- 仓库实测：`tests/test_denoise.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`JobConfig` 的字段散在三处 —— `__init__` 形参、`JOB_CONFIG_FIELDS`（`to_dict` 用，
自动遍历）、`from_dict`（**手写列表**，没有反射）。v0.18.0 加降噪时 `to_dict`
自动就带上了，但 `from_dict` 一开始漏写 —— 存档能存、读回来是 None，
表现为"重开程序后降噪设置没了"，而且**不报错**。
判据：加字段后跑一遍 `JobConfig.from_dict(cfg.to_dict())` 往返断言；
最好在 `test_denoise.py` 这类新字段测试里**固定**一条往返用例。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.076-new-config-field-three-places": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
