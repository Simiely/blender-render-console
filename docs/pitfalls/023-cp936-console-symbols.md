---
id: docs.pitfalls.023-cp936-console-symbols
title: "控制台符号要挑 cp936 编得出来的"
summary: "✗ ✓ ⚠ 不在 cp936 里，Windows 控制台写 stdout 会抛 UnicodeEncodeError。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: crash
scope: general
topics: ["windows", "cli", "python"]
symptom: "渲染失败时 CLI 直接崩在打印符号上，看不到真正的错误信息。"
cause: "简体中文 Windows 控制台默认 cp936，无法编码这些 Unicode 符号。"
detect: "在 cp936 控制台打印目标符号；抛 UnicodeEncodeError 即命中。"
avoid: "CLI 统一用 × / ※ 等 cp936 可编码符号；再兜一层 reconfigure(errors='replace')。"
recover: "1) 替换符号；2) 加 errors=replace；3) 用 test_cli.py 回归。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#23"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 控制台符号要挑 cp936 编得出来的

## 症状

渲染失败时 CLI 直接崩在打印符号上，看不到真正的错误信息。

## 根因

简体中文 Windows 控制台默认 cp936，无法编码这些 Unicode 符号。

## 判据

在 cp936 控制台打印目标符号；抛 UnicodeEncodeError 即命中。

## 避免

CLI 统一用 × / ※ 等 cp936 可编码符号；再兜一层 reconfigure(errors='replace')。

## 恢复

1) 替换符号；2) 加 errors=replace；3) 用 test_cli.py 回归。

## 证据

- 仓库实测：`brconsole/cli.py`
- 仓库实测：`tests/test_cli.py`
- 外部文档：<https://learn.microsoft.com/en-us/windows/win32/intl/code-page-identifiers>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`✗`(U+2717) / `✓`(U+2713) / `⚠`(U+26A0) **不在 cp936 里**，Windows 控制台 exe 的 stdout 写它们会抛 `UnicodeEncodeError`；CLI 里统一用 `×` / `※`（`→` `·` 这些是安全的）。再兜一层 `reconfigure(errors="replace")`。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.023-cp936-console-symbols": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`crash`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0111]]
