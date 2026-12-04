---
id: docs.pitfalls.042-stub-verification-must-verify
title: "打桩验证必须断言打桩真的生效"
summary: "字符串替换的锚点没匹配会静默空转，测试仍全绿，于是得到假的「这条测试有牙」。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["testing", "process"]
symptom: "号称「已用打桩验证」的测试，实际被测代码从未被改坏。"
cause: "替换脚本未检查命中数；锚点空格/换行不匹配时文件没变，测试当然通过。"
detect: "替换后立即 assert s2 != s；grep 确认桩在位；跑完恢复后再 grep 确认桩已移除。"
avoid: "三次确认缺一不可；grep -c 的结果要真的看一眼，不只看命令退出码。"
recover: "1) 重做打桩并留证据；2) 用 test_ 的失败结果证明有牙；3) 记录到复核说明。"
applies_to: ["docs.index"]
legacy_ref: "关键坑#42"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 打桩验证必须断言打桩真的生效

## 症状

号称「已用打桩验证」的测试，实际被测代码从未被改坏。

## 根因

替换脚本未检查命中数；锚点空格/换行不匹配时文件没变，测试当然通过。

## 判据

替换后立即 assert s2 != s；grep 确认桩在位；跑完恢复后再 grep 确认桩已移除。

## 避免

三次确认缺一不可；grep -c 的结果要真的看一眼，不只看命令退出码。

## 恢复

1) 重做打桩并留证据；2) 用 test_ 的失败结果证明有牙；3) 记录到复核说明。

## 证据

- 仓库记录：`DEVELOPMENT.md`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

要验证一条测试有没有牙，常用手法是临时把被测逻辑改坏、看它是否变红。但如果那次"改坏"是用**字符串替换**做的，**锚点没匹配就会静默空转** —— 文件根本没变、测试当然全绿，于是得出"这条测试有牙"的错误结论。2026-10-05 实测踩到：给 `locate.scan_root` 的深度限制打桩时锚点前导空格数写错，替换了个寂寞，`test_depth_limit` 照样通过，差点把一条**空转的测试**当成防线报出去（复查时才发现）。规矩：替换后先 `assert s2 != s`，再 `grep` 确认桩在位，跑完恢复后再 `grep` 确认桩没了 —— **三次确认，缺一不可**。同理：`grep -c` 的结果要真的看一眼，别只看命令有没有报错。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.042-stub-verification-must-verify": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
