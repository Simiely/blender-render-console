---
id: docs.pitfalls.018-pyinstaller-datas-order
title: "PyInstaller datas 的元组顺序是（源路径, 目标目录）"
summary: "Analysis.datas 入参写反仍能构建成功，但运行时文件不落地。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: general
topics: ["packaging", "python"]
symptom: "打包无报错、TOC 里也有记录，运行时却找不到随包数据文件。"
cause: "Analysis.datas 的条目是 (源路径, 目标目录)；a.datas/TOC 条目才是 (目标名, 源路径, 类型)。两套顺序不能混。"
detect: "构建后检查 dist 运行时的 _MEIPASS 是否真的出现该文件；只查构建日志/TOC 不够。"
avoid: "按 API 分别书写两种元组；打包脚本默认跑一次含完整流水线的自检。"
recover: "1) 改正 datas 顺序；2) 重打包；3) 跑自检确认真实读取成功。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#18"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# PyInstaller datas 的元组顺序是（源路径, 目标目录）

## 症状

打包无报错、TOC 里也有记录，运行时却找不到随包数据文件。

## 根因

Analysis.datas 的条目是 (源路径, 目标目录)；a.datas/TOC 条目才是 (目标名, 源路径, 类型)。两套顺序不能混。

## 判据

构建后检查 dist 运行时的 _MEIPASS 是否真的出现该文件；只查构建日志/TOC 不够。

## 避免

按 API 分别书写两种元组；打包脚本默认跑一次含完整流水线的自检。

## 恢复

1) 改正 datas 顺序；2) 重打包；3) 跑自检确认真实读取成功。

## 证据

- 仓库实测：`tools/build_exe.py`
- 外部文档：<https://pyinstaller.org/en/v6.22.0/spec-files.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

写反了**构建照样成功、TOC 里也有记录**，但运行时文件不落地。所以"打包成功"不等于"产物可用"，`tools/build_exe.py` 默认会跑一遍自检（含完整 core 流水线）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.018-pyinstaller-datas-order": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0115]]
