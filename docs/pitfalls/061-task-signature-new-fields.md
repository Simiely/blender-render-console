---
id: docs.pitfalls.061-task-signature-new-fields
title: "影响出图内容的字段必须同步进任务签名"
summary: "隐藏集合改了出图内容但没进签名，换集合续跑会混进旧断点的图。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: critical
severity: critical
silence: silent
scope: project:blender-render-console
topics: ["persistence", "quality"]
symptom: "改了「集合显示」后继续渲染，已完成帧还是旧集合的图，没有任何报错。"
cause: "task_signature 只含工程/输出/帧/场景；hide_render 不参与，旧断点被误判为同一任务。"
detect: "改隐藏集合后加载旧断点，检查是否被接受；接受即命中。"
avoid: "签名加字段、JobState 存字段、load 兼容旧断点（缺字段当空列表）；判据「这个字段变了已渲的帧还能用吗」。"
recover: "1) 扩签名；2) 旧断点失效重渲；3) 用 test_state.py 回归。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#61"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 90
confidence: high
related: []
---

# 影响出图内容的字段必须同步进任务签名

## 症状

改了「集合显示」后继续渲染，已完成帧还是旧集合的图，没有任何报错。

## 根因

task_signature 只含工程/输出/帧/场景；hide_render 不参与，旧断点被误判为同一任务。

## 判据

改隐藏集合后加载旧断点，检查是否被接受；接受即命中。

## 避免

签名加字段、JobState 存字段、load 兼容旧断点（缺字段当空列表）；判据「这个字段变了已渲的帧还能用吗」。

## 恢复

1) 扩签名；2) 旧断点失效重渲；3) 用 test_state.py 回归。

## 证据

- 仓库实测：`brconsole/state.py`
- 仓库实测：`tests/test_state.py`
- 仓库实测：`brconsole/guimodel/form.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

隐藏集合（`hide_render`）改了
出图内容，但帧号/output 都不变 —— 若签名只含旧的"工程+输出+帧+场景"，换了隐藏集合
续跑会拿旧断点混进新配置的图（静默错图）。对策：`task_signature()` 加字段 + `JobState`
存字段 + `load()` 兼容旧断点（缺字段当空列表）。同名规则适用于以后任何"覆盖渲染设置"
的新参数（色彩管理、视图层、采样器…）。判据一句话：**这个字段变了，已渲的帧还能用吗？
不能就必须进签名。**

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.061-task-signature-new-fields": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`critical`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：90 天

## 相关知识

- [[K-0106]]
