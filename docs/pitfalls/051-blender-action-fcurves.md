---
id: docs.pitfalls.051-blender-action-fcurves
title: "Blender 5.x 的 Action 已经没有 fcurves"
summary: "4.4 起换成 slotted actions，老写法 obj.animation_data.action.fcurves 直接 AttributeError。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: error
scope: version:5.2
topics: ["blender", "testing"]
symptom: "造测试场景时报 'Action' object has no attribute 'fcurves'，且异常被 Blender 吞掉只剩「文件不存在」。"
cause: "Action 数据模型改为 slotted actions，旧 fcurves 属性移除。"
detect: "在 5.2 执行老写法；抛 AttributeError 即命中；同时确认 --python-exit-code 1 已加。"
avoid: "造场景不做插值，直接逐帧 keyframe_insert；任何 --python-expr 都带 --python-exit-code 1。"
recover: "1) 改逐帧插入；2) 补退出码参数；3) 重跑冒烟确认场景生成。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#51"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# Blender 5.x 的 Action 已经没有 fcurves

## 症状

造测试场景时报 'Action' object has no attribute 'fcurves'，且异常被 Blender 吞掉只剩「文件不存在」。

## 根因

Action 数据模型改为 slotted actions，旧 fcurves 属性移除。

## 判据

在 5.2 执行老写法；抛 AttributeError 即命中；同时确认 --python-exit-code 1 已加。

## 避免

造场景不做插值，直接逐帧 keyframe_insert；任何 --python-expr 都带 --python-exit-code 1。

## 恢复

1) 改逐帧插入；2) 补退出码参数；3) 重跑冒烟确认场景生成。

## 证据

- 仓库实测：`tools/smoke_real_blender.py`
- 外部文档：<https://developer.blender.org/docs/release_notes/5.0/python_api/>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

4.4 起换成 slotted actions，老写法 `for fc in obj.animation_data.action.fcurves` 直接 `AttributeError: 'Action' object has no attribute 'fcurves'`（实测 5.2.2）。造测试场景时**别去改插值**——想要"每帧画面都不同"，直接**逐帧** `keyframe_insert`（`rotation_euler=(0,0,(f-1)*0.5)`），插值方式就无所谓了。另外用 `--python-expr` 建场景**必须带 `--python-exit-code 1`**：不带的话上面那个 AttributeError 会被 Blender 吞掉，只剩"文件不存在"这一个现象（AGENTS 坑 5 的原样重演）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.051-blender-action-fcurves": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`error`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0057]]
