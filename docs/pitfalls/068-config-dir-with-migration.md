---
id: docs.pitfalls.068-config-dir-with-migration
title: "换配置/存档目录时必须迁移旧用户数据"
summary: "从 %LOCALAPPDATA% 改到程序目录时只改路径常量，用户历史任务会全部「消失」。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["persistence", "windows"]
symptom: "升级后队列/断点全空，旧目录里文件还在。"
cause: "只替换 store_dir 常量，没有搬迁逻辑；打包版还容易误用 _MEIPASS（每次启动都变）。"
detect: "在旧目录放 pending/queue/prefs，升级后启动，检查是否被搬迁并写迁移标记。"
avoid: "用 sys.executable 父目录（打包）或 brconsole 父目录（源码）；目标为空且旧目录有文件时整体搬迁一次；BRC_STORE_DIR 仍最高优先。"
recover: "1) 补迁移；2) 加迁移标记防重复；3) 用隔离目录回归。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#68"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 换配置/存档目录时必须迁移旧用户数据

## 症状

升级后队列/断点全空，旧目录里文件还在。

## 根因

只替换 store_dir 常量，没有搬迁逻辑；打包版还容易误用 _MEIPASS（每次启动都变）。

## 判据

在旧目录放 pending/queue/prefs，升级后启动，检查是否被搬迁并写迁移标记。

## 避免

用 sys.executable 父目录（打包）或 brconsole 父目录（源码）；目标为空且旧目录有文件时整体搬迁一次；BRC_STORE_DIR 仍最高优先。

## 恢复

1) 补迁移；2) 加迁移标记防重复；3) 用隔离目录回归。

## 证据

- 仓库实测：`brconsole/taskstore.py`
- 仓库实测：`tests/test_taskstore.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

v0.13.1 前
`taskstore.store_dir()` 固定返回 `%LOCALAPPDATA%\blender-render-console\`，用户明确
要求"配置跟着程序走、不要把系统弄乱"。改为程序所在目录下建 `blender-render-console\`
子目录：打包用 `sys.executable` 的父目录（**不是** `_MEIPASS`，那是每次启动都变的
临时解压目录），源码用 `brconsole/` 的父目录；`BRC_APP_DIR` 可覆盖供测试隔离，
`BRC_STORE_DIR` 仍最高优先（demo/自检隔离）。切换时**必须迁移旧存档**：
目标目录还没有文件、旧目录有 pending/queue/prefs 时整体搬过去并写迁移标记，
只搬一次，用户历史任务不丢。判据：**换配置目录时先问"已有用户数据怎么办"，
"改个路径常量"从来不是完整修复**。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.068-config-dir-with-migration": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0007]]
