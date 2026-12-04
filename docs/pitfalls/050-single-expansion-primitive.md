---
id: docs.pitfalls.050-single-expansion-primitive
title: "同一个展开规则必须收成一个原语，两条入口都调它"
summary: "帧号展开在 CLI 与界面各写一遍，会慢慢漂开且不报错。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["architecture", "testing"]
symptom: "CLI 渲的帧与界面显示的帧不一致；两边单测各自都绿。"
cause: "同一规则两份实现，没有共享原语与交叉契约测试。"
detect: "搜索 range(a, b+1, step) 类实现；出现两处即风险。"
avoid: "收成 core.expand_segment()，parse_frames 与 segments_to_frames 都调它，并用 test_matches_expand_segment 锁住。"
recover: "1) 抽原语；2) 删重复实现；3) 加交叉测试。"
applies_to: ["docs.walkthrough.audit-deadcode-r1"]
legacy_ref: "关键坑#50"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 同一个展开规则必须收成一个原语，两条入口都调它

## 症状

CLI 渲的帧与界面显示的帧不一致；两边单测各自都绿。

## 根因

同一规则两份实现，没有共享原语与交叉契约测试。

## 判据

搜索 range(a, b+1, step) 类实现；出现两处即风险。

## 避免

收成 core.expand_segment()，parse_frames 与 segments_to_frames 都调它，并用 test_matches_expand_segment 锁住。

## 恢复

1) 抽原语；2) 删重复实现；3) 加交叉测试。

## 证据

- 仓库实测：`brconsole/core.py`
- 仓库实测：`brconsole/guimodel/frames.py`
- 仓库实测：`tests/test_gui_model.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

帧号展开（`range(a, b+1, step)`）原先只在 `parse_frames` 里；界面改成帧段列表后就出现了"再写一遍"的诱惑 —— 那会让 CLI 渲的帧与界面显示的帧慢慢漂开且**不报错**。现在收成 `core.expand_segment()`，`parse_frames`（文本入口）与 `guimodel.segments_to_frames()`（段入口）都调它，并用 `test_matches_expand_segment` 把两条路锁在一起。判断"要不要收"的标准很朴素：**这条规则我能不能用一句话说清**（"闭区间 + 按步长取，起大于止就交换"能），能说清就该只有一份实现。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.050-single-expansion-primitive": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0120]]
