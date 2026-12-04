---
id: docs.pitfalls.074-freeze-source-during-build
title: "打包期间不许改源码，否则版本号会在同一个构建里读到两个值"
summary: "生成 version 文件时读到 0.15.0，自检时源码已改成 0.16.0，资源与自检各说一套。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["process", "packaging"]
symptom: "exe 文件资源是旧版本、标题栏是新版本；自检「通过」但两者不一致。"
cause: "构建过程跨了几分钟，期间源码被修改；自检的「期望值」也是现读源码。"
detect: "打包前记录 __version__；打包后用 Get-Item 的 VersionInfo.FileVersion 复核文件资源，不只信自检输出。"
avoid: "构建期间冻结源码；版本号只从 brconsole/__init__.py 现读一次；发布前人工核对资源版本。"
recover: "1) 回滚源码改动；2) 重新打包；3) 核对文件资源版本。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#74"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 打包期间不许改源码，否则版本号会在同一个构建里读到两个值

## 症状

exe 文件资源是旧版本、标题栏是新版本；自检「通过」但两者不一致。

## 根因

构建过程跨了几分钟，期间源码被修改；自检的「期望值」也是现读源码。

## 判据

打包前记录 __version__；打包后用 Get-Item 的 VersionInfo.FileVersion 复核文件资源，不只信自检输出。

## 避免

构建期间冻结源码；版本号只从 brconsole/__init__.py 现读一次；发布前人工核对资源版本。

## 恢复

1) 回滚源码改动；2) 重新打包；3) 核对文件资源版本。

## 证据

- 仓库实测：`tools/build_exe.py`
- 仓库实测：`brconsole/__init__.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

v0.16.0 打包时，
`build_exe.py` 在 15:36:15 生成 version 文件（读到 0.15.0），打包自检在 15:36:23
读 `__version__`（此时已被改成 0.16.0）→ **exe 资源是旧版、自检却报新版**，
两者都"通过"，只有点开窗口标题才露馅（标题用的是运行时 `__version__`）。
这不是脚本 bug，是操作时序：**构建期间源码必须冻结**。
判据：打包前 `grep __version__` 记下值；打包后**用 `Get-Item xxx.exe` 的
`VersionInfo.FileVersion` 复核文件资源**，不要只信自检输出里的"期望/实际"——
那个"期望"是自检当时现读的源码，源码变了它也跟着变。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.074-freeze-source-during-build": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0045]]
