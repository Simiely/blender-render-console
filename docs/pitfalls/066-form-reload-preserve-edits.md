---
id: docs.pitfalls.066-form-reload-preserve-edits
title: "重读配置不能覆盖用户手选"
summary: "「集合显示」勾选与 hidden_collections 语义相反；重读工程时无条件重建勾选区，手选被抹回全选。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["gui", "persistence"]
symptom: "取消勾选某集合后再点「读取配置」，隐藏设置丢失，渲染时该隐藏的没隐藏。"
cause: "从数据源重填表单时没有保留界面上的未落盘修改。"
detect: "改勾选后重读同一工程，比对 hidden_collections；变回 [] 即命中。"
avoid: "重读同一工程时把当前勾选态作为 preferred_hidden 传进去；勾选即时回显「已隐藏 N 个」；启动日志写本次集合设置。"
recover: "1) 保留手选；2) 加往返用例；3) 真窗口操作核对。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#66"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 重读配置不能覆盖用户手选

## 症状

取消勾选某集合后再点「读取配置」，隐藏设置丢失，渲染时该隐藏的没隐藏。

## 根因

从数据源重填表单时没有保留界面上的未落盘修改。

## 判据

改勾选后重读同一工程，比对 hidden_collections；变回 [] 即命中。

## 避免

重读同一工程时把当前勾选态作为 preferred_hidden 传进去；勾选即时回显「已隐藏 N 个」；启动日志写本次集合设置。

## 恢复

1) 保留手选；2) 加往返用例；3) 真窗口操作核对。

## 证据

- 仓库实测：`brconsole/guimodel/form.py`
- 仓库实测：`brconsole/gui_app.py`
- 仓库实测：`tests/test_gui_model.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

UI v2 的
「集合显示」勾选（勾=显示）与底层 `hidden_collections`（存隐藏名）语义相反，转换只在
`guimodel.form.hidden_from_checks/checks_from_hidden` 一处做。但 `_fill_from_detail`
每次读配置都无条件调 `_set_collections` 按工程 `hide_render` 现状重建勾选区 ——
用户取消勾选某集合后再点一次「读取配置」，手选被抹回全选，`hidden_collections` 变回
`[]`，渲染时该隐藏的集合没隐藏。修复：重读**同一工程**时把当前勾选态作为
`preferred_hidden` 传进去保留；勾选即时回显"已隐藏 N 个"；`_launch` 在日志里明确写
本次集合设置。判据：**凡是"从数据源重填表单"的路径，先问有没有用户未落盘的修改会
被这次重填吞掉**（坑 6/7 的往返版）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.066-form-reload-preserve-edits": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
