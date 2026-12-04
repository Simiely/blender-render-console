---
id: docs.pitfalls.010-engine-enum-not-capability
title: "别拿 RenderSettings.engine 的 enum_items 当能力清单"
summary: "Cycles 是 addon，-b 启动初期枚举里没有它，但直接赋值 CYCLES 是成功的。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: version:5.2
topics: ["blender", "rendering"]
symptom: "界面把 CYCLES 判成不可用，只剩 EEVEE；或写 scene.engine 时静默 AttributeError。"
cause: "enum 延迟刷新：无头启动初期 Cycles 尚未注册进 enum_items；引擎属性在 scene.render.engine，不在 scene.engine。"
detect: "启动后打印 scene.render.engine 的 enum_items，再尝试赋值 CYCLES 并回读；枚举缺但赋值成功即证明不能按枚举过滤。"
avoid: "能力判断以「赋值 + 回读」为准，不按 enum_items 过滤；统一访问 scene.render.engine。"
recover: "1) 改判断逻辑；2) 用假 Blender / 真机各验一次；3) 确认 EEVEE 名称用 BLENDER_EEVEE（5.2 不认 _NEXT）。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#10"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 别拿 RenderSettings.engine 的 enum_items 当能力清单

## 症状

界面把 CYCLES 判成不可用，只剩 EEVEE；或写 scene.engine 时静默 AttributeError。

## 根因

enum 延迟刷新：无头启动初期 Cycles 尚未注册进 enum_items；引擎属性在 scene.render.engine，不在 scene.engine。

## 判据

启动后打印 scene.render.engine 的 enum_items，再尝试赋值 CYCLES 并回读；枚举缺但赋值成功即证明不能按枚举过滤。

## 避免

能力判断以「赋值 + 回读」为准，不按 enum_items 过滤；统一访问 scene.render.engine。

## 恢复

1) 改判断逻辑；2) 用假 Blender / 真机各验一次；3) 确认 EEVEE 名称用 BLENDER_EEVEE（5.2 不认 _NEXT）。

## 证据

- 仓库实测：`brconsole/driver.py`
- 仓库实测：`brconsole/guimodel/form.py`
- 外部文档：<https://docs.blender.org/api/current/bpy.types.RenderSettings.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

Cycles 是 addon，`-b` 启动初期 enum 里只有 `['BLENDER_EEVEE']`，但**直接赋值 `'CYCLES'` 是成功的**——enum 延迟刷新，按清单过滤会把可用引擎误判为不可用。另外引擎属性在 `scene.render.engine`，**不在 `scene.engine`**（写成后者会静默抛 AttributeError）。5.2 只认 `BLENDER_EEVEE`，不认 `BLENDER_EEVEE_NEXT`。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.010-engine-enum-not-capability": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0096]]
