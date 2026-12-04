---
id: docs.pitfalls.020-icon-scaling-per-size
title: "小图标不能靠等比缩放"
summary: "256px 图标直接缩到 16px，圆角被抗锯齿吃掉，任务栏里糊成一个圆。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["gui", "packaging"]
symptom: "任务栏/资源管理器里的图标看不清图形，只剩一团色块；大图预览却正常。"
cause: "高分辨率细节按比例缩小后小于 1px，抗锯齿把细线与圆角抹平；16px 需要单独设计轮廓。"
detect: "生成 --sheet 跨尺寸对照图，逐尺寸看 16px 是否可辨认。"
avoid: "make_icon.py 按尺寸分档（≤20 / ≤28 / ≤40 / ≥48）分别绘制；打包前必须看对照图。"
recover: "1) 调整分档参数；2) 重生成 ico；3) 重新打包并核对任务栏图标。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#20"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 小图标不能靠等比缩放

## 症状

任务栏/资源管理器里的图标看不清图形，只剩一团色块；大图预览却正常。

## 根因

高分辨率细节按比例缩小后小于 1px，抗锯齿把细线与圆角抹平；16px 需要单独设计轮廓。

## 判据

生成 --sheet 跨尺寸对照图，逐尺寸看 16px 是否可辨认。

## 避免

make_icon.py 按尺寸分档（≤20 / ≤28 / ≤40 / ≥48）分别绘制；打包前必须看对照图。

## 恢复

1) 调整分档参数；2) 重生成 ico；3) 重新打包并核对任务栏图标。

## 证据

- 仓库实测：`tools/make_icon.py`
- 仓库记录：`assets/app.ico`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

把 256px 那张缩到 16px，圆角会被抗锯齿啃掉、整块糊成"一个圆"，三角只剩几个点 —— 而任务栏/资源管理器里显示的**正是** 16px。`tools/make_icon.py` 的 `profile()` 按尺寸分档（≤20 / ≤28 / ≤40 / ≥48），改完图标**必须 `--sheet` 看跨尺寸对照图**再打包。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.020-icon-scaling-per-size": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0117]]
