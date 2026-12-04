---
id: docs.pitfalls.031-dropdown-single-source
title: "界面下拉别维护「显示值 / 实际值」两张表"
summary: "中文文案表没人引用、界面写裸值表，下拉会直接露出 1/3/5/unlimited。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["gui", "architecture"]
symptom: "下拉框显示英文裸值，中文选项从未出现；另一张表成了死代码。"
cause: "显示与解析各维护一张映射表，控件绑定了错误的那张；两表逐渐分叉。"
detect: "grep 下拉常量表的引用；只命中定义侧即死表；真窗口看选项文案。"
avoid: "下拉只放一种字符串，显示与解析共用（如 core.parse_restart_limit 解析「5 次（默认）」）。"
recover: "1) 删掉多余映射表；2) 绑定单一文案源；3) 用 test_gui_model.py 回归。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#31"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 界面下拉别维护「显示值 / 实际值」两张表

## 症状

下拉框显示英文裸值，中文选项从未出现；另一张表成了死代码。

## 根因

显示与解析各维护一张映射表，控件绑定了错误的那张；两表逐渐分叉。

## 判据

grep 下拉常量表的引用；只命中定义侧即死表；真窗口看选项文案。

## 避免

下拉只放一种字符串，显示与解析共用（如 core.parse_restart_limit 解析「5 次（默认）」）。

## 恢复

1) 删掉多余映射表；2) 绑定单一文案源；3) 用 test_gui_model.py 回归。

## 证据

- 仓库实测：`brconsole/guimodel/form.py`
- 仓库实测：`brconsole/core.py`
- 仓库实测：`tests/test_gui_model.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

本项目曾同时有 `RESTART_CHOICES`（中文文案 → 值）和 `RESTART_VALUES`（裸值），界面写的是后者 → 下拉框里直接显示 `1/3/5/10/unlimited`，英文 `unlimited` 露在界面上，而中文那套**从没被任何控件引用**（死代码）。现在下拉只放中文文案，交给 `core.parse_restart_limit` 解析（`"5 次（默认）"`→5、`"一直重启，直到全部渲完"`→不限）。能用同一个字符串既显示又解析，就别搞映射层。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.031-dropdown-single-source": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
