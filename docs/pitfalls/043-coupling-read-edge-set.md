---
id: docs.pitfalls.043-coupling-read-edge-set
title: "耦合指标要按边集合读，不能只比计数大小"
summary: "Ce 从 9 到 8 可能只是换了一条边，数量变小不等于依赖变干净。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: low
silence: silent
scope: project:blender-render-console
topics: ["architecture", "testing"]
symptom: "重构后指标降了 1，实际是去掉 cli、加上包根，依赖质量没改善。"
cause: "只看计数丢失了边的身份；解析器前后修过 bug 时，数字口径也不同。"
detect: "打印边集合并逐条对比改前改后；或直接断言「某条不该有的边消失了」。"
avoid: "指标只在同一把尺子下比较；重构验收写清目标边而不是目标数字。"
recover: "1) 恢复边集合对比；2) 重记基线；3) 在架构报告里标注口径。"
applies_to: ["docs.walkthrough.optimization-roadmap"]
legacy_ref: "关键坑#43"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 耦合指标要按边集合读，不能只比计数大小

## 症状

重构后指标降了 1，实际是去掉 cli、加上包根，依赖质量没改善。

## 根因

只看计数丢失了边的身份；解析器前后修过 bug 时，数字口径也不同。

## 判据

打印边集合并逐条对比改前改后；或直接断言「某条不该有的边消失了」。

## 避免

指标只在同一把尺子下比较；重构验收写清目标边而不是目标数字。

## 恢复

1) 恢复边集合对比；2) 重记基线；3) 在架构报告里标注口径。

## 证据

- 仓库实测：`tools/arch_metrics.py`
- 仓库记录：`DEVELOPMENT.md`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

重构完对比 `Ce` 从 9 变 8，就以为"少依赖一个模块"——其实那次是**换了一条边**（去掉 `cli`、加了包根），数量根本没变。"数字变小"和"依赖变干净"是两件事。正确读法：把**边集合**打出来逐条比（`tools/arch_metrics.py` 的历史对比），或者干脆盯"某条不该有的边还在不在"。同理，指标只在**同一把尺子**下才可比 —— 解析器中途修过 bug 的话，改前改后的数字根本不是同一口径（本项目的解析器前后修了 4 个盲点，早期数字与现在的不可比）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.043-coupling-read-edge-set": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`low`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0008]]
