---
id: docs.pitfalls.029-scene-activation-verify
title: "指定场景必须回读校验"
summary: "-S 不存在的场景只打印一行英文、退出码仍是 0，然后照常渲染默认场景。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: critical
severity: critical
silence: silent
scope: version:5.2
topics: ["blender", "cli", "output"]
symptom: "选错场景名后得到一整套错图，界面还报「全部完成」。"
cause: "Blender 对无效 -S 不返回失败，继续用默认场景渲染；外层没有回读实际场景。"
detect: "传一个不存在的场景名，检查退出码与产物；退出码 0 且产物来自默认场景即命中。"
avoid: "driver.activate_scene() 自己切 bpy.context.window.scene 并回读；scene_ok=False 时先 cancel 再 raise。"
recover: "1) 补回读校验；2) 界面在开始前拦截无效场景；3) 真机用双场景工程验证产物尺寸。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#29"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 90
confidence: high
related: []
---

# 指定场景必须回读校验

## 症状

选错场景名后得到一整套错图，界面还报「全部完成」。

## 根因

Blender 对无效 -S 不返回失败，继续用默认场景渲染；外层没有回读实际场景。

## 判据

传一个不存在的场景名，检查退出码与产物；退出码 0 且产物来自默认场景即命中。

## 避免

driver.activate_scene() 自己切 bpy.context.window.scene 并回读；scene_ok=False 时先 cancel 再 raise。

## 恢复

1) 补回读校验；2) 界面在开始前拦截无效场景；3) 真机用双场景工程验证产物尺寸。

## 证据

- 仓库实测：`brconsole/driver.py`
- 仓库实测：`brconsole/core.py`
- 仓库实测：`tools/smoke_real_blender.py`
- 外部文档：<https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`blender -b x.blend -S 不存在的场景` 只往 stdout 打一行英文 `Can't find scene: 'xx'`，**退出码仍是 0**，然后照常用默认场景渲染（实测 5.2.2）—— 选错场景会静默渲出一整套错图。所以 `driver.activate_scene()` 自己切（`bpy.context.window.scene = target`，实测 `-b` 下 window **不是** None，切完渲染出的就是目标场景）+ 回读校验 + 中文告警；界面还在按下「开始渲染」前拦一道（读到的场景列表里没有这个名字就报错）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.029-scene-activation-verify": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`critical`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：90 天

## 相关知识

- [[K-0097]]
