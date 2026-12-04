---
id: docs.pitfalls.012-stdout-split-on-cr
title: "读 Blender stdout 要按 \\r 切行"
summary: "采样进度用 \\r 原地刷新，只按 \\n 切会把整轮进度挤成一行、无法实时解析。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["process", "observability", "cli"]
symptom: "日志要到进程结束才出现，或整轮进度只有一条不断变长的行。"
cause: "Blender 用回车覆盖当前行输出采样进度；按行读取的默认实现只认换行。"
detect: "用 readline 读 10 秒，统计收到的行数；若远少于屏幕刷新次数即命中。"
avoid: "bufsize=0 + 分块 read(256)，按 \\r 与 \\n 一起切分。"
recover: "1) 改 core._pump 的分块读取；2) 用 test_core.py 的假进程输出回归；3) 真机看进度是否逐采样刷新。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#12"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 读 Blender stdout 要按 \r 切行

## 症状

日志要到进程结束才出现，或整轮进度只有一条不断变长的行。

## 根因

Blender 用回车覆盖当前行输出采样进度；按行读取的默认实现只认换行。

## 判据

用 readline 读 10 秒，统计收到的行数；若远少于屏幕刷新次数即命中。

## 避免

bufsize=0 + 分块 read(256)，按 \r 与 \n 一起切分。

## 恢复

1) 改 core._pump 的分块读取；2) 用 test_core.py 的假进程输出回归；3) 真机看进度是否逐采样刷新。

## 证据

- 仓库实测：`brconsole/core.py`
- 仓库实测：`tests/test_core.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

采样进度是 `\r` 原地刷新的，只按 `\n` 切会让整轮进度挤成一行。现在用 `bufsize=0` + 分块 `read(256)` 再按 `\r`/`\n` 切（见 `core._pump`），既实时又不逐字节慢跑。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.012-stdout-split-on-cr": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0092]]
