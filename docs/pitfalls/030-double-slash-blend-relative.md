---
id: docs.pitfalls.030-double-slash-blend-relative
title: "// 是相对 .blend 目录，不是绝对路径"
summary: "Blender 默认输出路径以 // 开头，会被「Windows 上 / 开头即不存在」规则误丢。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: version:5.2
topics: ["blender", "output"]
symptom: "输出模板永远退化成「工程名_####」，多场景之间看不出区别。"
cause: "//xxx 表示相对 .blend 所在目录，但字面上以 / 开头；路径归类时被当成无效绝对路径。"
detect: "读一个使用 //out 的工程，检查 output_template_from 的返回值；退化成工程名即命中。"
avoid: "判断前先把 //xxx 展开成 <工程目录>/xxx，再做绝对化/无效路径判定。"
recover: "1) 补 // 展开；2) 用 test_inspect.py 覆盖；3) 真机读多场景工程核对模板。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#30"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# // 是相对 .blend 目录，不是绝对路径

## 症状

输出模板永远退化成「工程名_####」，多场景之间看不出区别。

## 根因

//xxx 表示相对 .blend 所在目录，但字面上以 / 开头；路径归类时被当成无效绝对路径。

## 判据

读一个使用 //out 的工程，检查 output_template_from 的返回值；退化成工程名即命中。

## 避免

判断前先把 //xxx 展开成 <工程目录>/xxx，再做绝对化/无效路径判定。

## 恢复

1) 补 // 展开；2) 用 test_inspect.py 覆盖；3) 真机读多场景工程核对模板。

## 证据

- 仓库实测：`brconsole/inspect.py`
- 仓库实测：`tests/test_inspect.py`
- 外部文档：<https://docs.blender.org/manual/en/latest/files/blend/path.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

Blender 的**默认**输出路径就长这样，它和 `/tmp` 一样以 `/` 开头，会被 `output_template_from()` 里"Windows 上以 `/` 开头 = 不存在"那条规则一起丢掉 → 输出模板永远退化成 `工程名_####`，多场景之间也看不出区别。判断之前先把 `//xxx` 展开成 `<工程目录>/xxx`。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.030-double-slash-blend-relative": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0100]]
