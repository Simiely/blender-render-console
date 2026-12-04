---
id: docs.pitfalls.016-blender-tmp-default-path
title: "Blender 默认输出路径 /tmp 等于没设置"
summary: ".blend 里 render.filepath 默认是 /tmp，透传会得到不存在的目录。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: version:5.2
topics: ["blender", "output"]
symptom: "读取配置后输出模板显示 /tmp 或空目录，点开始渲染报路径不存在/写到意外位置。"
cause: "Blender 工程默认 filepath 是 /tmp（Windows 上也一样），它不代表用户真的选了这个目录。"
detect: "读一个未改过输出路径的工程，检查 filepath 是否为 /tmp；用 output_template_from 断言回退到工程目录。"
avoid: "inspect.output_template_from 把 /tmp 与 Windows 上以 / 开头的路径退回工程目录。"
recover: "1) 修正回退规则；2) 用 test_inspect.py 的默认路径用例回归；3) 真机读配置核对。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#16"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# Blender 默认输出路径 /tmp 等于没设置

## 症状

读取配置后输出模板显示 /tmp 或空目录，点开始渲染报路径不存在/写到意外位置。

## 根因

Blender 工程默认 filepath 是 /tmp（Windows 上也一样），它不代表用户真的选了这个目录。

## 判据

读一个未改过输出路径的工程，检查 filepath 是否为 /tmp；用 output_template_from 断言回退到工程目录。

## 避免

inspect.output_template_from 把 /tmp 与 Windows 上以 / 开头的路径退回工程目录。

## 恢复

1) 修正回退规则；2) 用 test_inspect.py 的默认路径用例回归；3) 真机读配置核对。

## 证据

- 仓库实测：`brconsole/inspect.py`
- 仓库实测：`tests/test_inspect.py`
- 外部文档：<https://docs.blender.org/api/current/bpy.types.RenderSettings.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`.blend` 里 `render.filepath` 默认就是它（Windows 上也一样），直接透传会填出一个不存在的目录；`inspect.output_template_from` 会把 `/tmp` 与 Windows 上的 `/` 开头路径都退回工程目录。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.016-blender-tmp-default-path": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0099]]
