---
id: docs.pitfalls.064-cycles-device-two-parts
title: "Cycles 的设备是两段信息，单读一段会显示空白"
summary: "scene.cycles.device 只有 CPU/GPU，真正的后端在 compute_device_type。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: version:5.2
topics: ["blender", "gui"]
symptom: "GPU 工程在设备下拉里显示空白；读配置看起来成功。"
cause: "只读 scene.cycles.device 得到 GPU，不在 CUDA/OptiX 等候选表里；后端类型在 preferences.addons['cycles'].preferences.compute_device_type。"
detect: "读一个 GPU 工程，打印两处值；只读前者时下拉为空即命中。"
avoid: "回填复用 guimodel.form.fields_from_detail()（先判 CPU、否则取 compute_device_type）；inspect 不能加 --factory-startup。"
recover: "1) 改回填；2) 用 test_inspect/test_gui_model 回归；3) 真机读 GPU 工程核对下拉。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#64"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# Cycles 的设备是两段信息，单读一段会显示空白

## 症状

GPU 工程在设备下拉里显示空白；读配置看起来成功。

## 根因

只读 scene.cycles.device 得到 GPU，不在 CUDA/OptiX 等候选表里；后端类型在 preferences.addons['cycles'].preferences.compute_device_type。

## 判据

读一个 GPU 工程，打印两处值；只读前者时下拉为空即命中。

## 避免

回填复用 guimodel.form.fields_from_detail()（先判 CPU、否则取 compute_device_type）；inspect 不能加 --factory-startup。

## 恢复

1) 改回填；2) 用 test_inspect/test_gui_model 回归；3) 真机读 GPU 工程核对下拉。

## 证据

- 仓库实测：`brconsole/inspect.py`
- 仓库实测：`brconsole/guimodel/form.py`
- 仓库实测：`tests/test_inspect.py`
- 外部文档：<https://docs.blender.org/api/current/bpy.types.CyclesPreferences.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`scene.cycles.device` 只有
`CPU`/`GPU` 两值，用户真正选的后端（CUDA/OptiX/HIP/oneAPI）在
`preferences.addons["cycles"].preferences.compute_device_type`。只读前者 → GPU 工程在
设备下拉里显示空白（`GPU` 不在候选表里）。回填一律复用
`guimodel.form.fields_from_detail()`，它已按"先判 CPU、否则取 compute_device_type"处理。
另：`inspect` **不能**加 `--factory-startup`，否则用户偏好不加载、`compute_device_type`
恒为 `NONE`（本机实测：带用户配置读到 `CUDA`，加该参数读到 `NONE`）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.064-cycles-device-two-parts": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0101]]
