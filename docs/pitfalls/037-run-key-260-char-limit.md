---
id: docs.pitfalls.037-run-key-260-char-limit
title: "Run 项的数据值上限 260 个字符"
summary: "命令行超 260 字符时写入成功但开机不执行；且 Run 项执行时机不保证。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: general
topics: ["windows", "process"]
symptom: "自启开关显示已开启，重启后程序没有起来；注册表里确实有值。"
cause: "KB 179365 规定 Run 项命令行不得超过 260 字符；超限写入不报错但不执行。另外系统可能延迟执行 Run 项，不是登录后立刻运行。"
detect: "读取登记命令行的长度，>260 即命中；用 Process Monitor 观察登录后是否启动。"
avoid: "enable() 超限直接拒绝并提示把程序挪到更短目录；不要假设 Run 项会立刻执行。"
recover: "1) 缩短路径/参数；2) 重新登记；3) 重启验证。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#37"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# Run 项的数据值上限 260 个字符

## 症状

自启开关显示已开启，重启后程序没有起来；注册表里确实有值。

## 根因

KB 179365 规定 Run 项命令行不得超过 260 字符；超限写入不报错但不执行。另外系统可能延迟执行 Run 项，不是登录后立刻运行。

## 判据

读取登记命令行的长度，>260 即命中；用 Process Monitor 观察登录后是否启动。

## 避免

enable() 超限直接拒绝并提示把程序挪到更短目录；不要假设 Run 项会立刻执行。

## 恢复

1) 缩短路径/参数；2) 重新登记；3) 重启验证。

## 证据

- 仓库实测：`brconsole/autostart.py`
- 仓库实测：`tests/test_autostart.py`
- 外部文档：<https://support.microsoft.com/en-us/help/179365>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

Microsoft KB 179365 原文 "The data value for a key is a command line no longer than 260 characters." 超了**写入本身会成功**、开机却不执行 —— "开关开着、功能没生效"是最坏的状态（用户只会以为自己没设对）。`autostart.enable()` 超限直接拒绝并提示把程序挪到更短的目录。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.037-run-key-260-char-limit": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0108]]
