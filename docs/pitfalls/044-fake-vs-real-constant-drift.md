---
id: docs.pitfalls.044-fake-vs-real-constant-drift
title: "测试替身与真实现的常量表会分叉，且分叉时全绿"
summary: "假 Blender 只有 3 种扩展名、真 driver 有 13 种，TIFF 文件名问题所有假进程测试都验不到。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["testing", "architecture"]
symptom: "用户用 TIFF 时文件名莫名多个后缀；单测与打包自检全绿。"
cause: "同一个规则在替身与真实现各写一遍，没有契约用例把它们锁在一起。"
detect: "对比替身与真实现的常量表/规则列表；找出只存在于一侧的项。"
avoid: "加逐项相等的契约用例（tests/test_driver_contract.py）；同一规则只留一份实现。"
recover: "1) 补契约用例；2) 修分叉项；3) 跑全量单测确认。"
applies_to: ["docs.walkthrough.audit-deadcode-r1"]
legacy_ref: "关键坑#44"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 测试替身与真实现的常量表会分叉，且分叉时全绿

## 症状

用户用 TIFF 时文件名莫名多个后缀；单测与打包自检全绿。

## 根因

同一个规则在替身与真实现各写一遍，没有契约用例把它们锁在一起。

## 判据

对比替身与真实现的常量表/规则列表；找出只存在于一侧的项。

## 避免

加逐项相等的契约用例（tests/test_driver_contract.py）；同一规则只留一份实现。

## 恢复

1) 补契约用例；2) 修分叉项；3) 跑全量单测确认。

## 证据

- 仓库实测：`tests/fake_blender.py`
- 仓库实测：`tests/test_driver_contract.py`
- 仓库实测：`brconsole/driver.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`tests/fake_blender.py` 自己有一份输出扩展名表，只有 PNG/JPEG/EXR **三项**，而真 driver 有 13 项 —— 于是"TIFF 的输出文件名对不对"这件事，**用假 Blender 跑的所有测试都验不到**，打包自检用的又正是假 Blender。这类分叉不会报错、不会变红，只会在用户真用 TIFF 时以"文件名莫名多了个后缀"的形式出现。对策：**给替身与真实现之间加一条逐项相等的契约用例**（`tests/test_driver_contract.py`），改了一边没改另一边立刻红。同理，只要"同一个规则在两处各写一遍"，就该有一条测试把它们锁在一起。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.044-fake-vs-real-constant-drift": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0119]]
