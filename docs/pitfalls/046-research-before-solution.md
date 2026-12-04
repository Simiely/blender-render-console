---
id: docs.pitfalls.046-research-before-solution
title: "方案选型先检索再定，第一个想法不等于方案"
summary: "单实例锁第一反应「锁文件 + PID」是反模式，微软推荐命名互斥量。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["process", "windows"]
symptom: "自研锁文件在崩溃后留下残锁，PID 复用导致误判，或 check-then-create 竞态。"
cause: "未检索就实现，忽略了平台已有原语与已知反模式。"
detect: "写下方案后先搜官方文档/已知事故；找不到外部佐证时不要动手。"
avoid: "两条腿确认：自己的复现 + 外部佐证；列计划再按计划做。"
recover: "1) 改用命名互斥量；2) 用 test_applock.py 回归；3) 真机双开验证。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#46"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 方案选型先检索再定，第一个想法不等于方案

## 症状

自研锁文件在崩溃后留下残锁，PID 复用导致误判，或 check-then-create 竞态。

## 根因

未检索就实现，忽略了平台已有原语与已知反模式。

## 判据

写下方案后先搜官方文档/已知事故；找不到外部佐证时不要动手。

## 避免

两条腿确认：自己的复现 + 外部佐证；列计划再按计划做。

## 恢复

1) 改用命名互斥量；2) 用 test_applock.py 回归；3) 真机双开验证。

## 证据

- 仓库实测：`brconsole/applock.py`
- 仓库实测：`tests/test_applock.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

单实例锁第一反应是"锁文件 + PID"，检索后发现那是反模式（残锁挡人 / PID 复用误判 / check-then-create 竞态），微软推荐命名互斥量（崩溃自动回收、原子创建）。确认"是真问题"的两条腿：自己的复现 + 外部佐证（Blender 官方 #37974 正是同款事故）—— 两腿都齐才动手，列了计划再按计划做。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.046-research-before-solution": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0090]]
