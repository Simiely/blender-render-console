---
id: docs.pitfalls.007-msi-service-unavailable
title: "本机 MSI 服务不可用，别依赖 .msi 安装路线"
summary: "msiexec 报 0x80070643，任何 .msi 静默安装（含 python.org 安装包）都走不通。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: error
scope: project:blender-render-console
topics: ["windows", "packaging"]
symptom: "静默安装 Python/tcl 组件时返回 0x80070643，安装目录没有产物。"
cause: "本机 Windows Installer 服务不可用；这不是脚本参数问题，重试也不会成功。"
detect: "运行 msiexec /? 或任意 .msi /quiet，看是否返回 0x80070643。"
avoid: "依赖 .msi 的路线一律放弃；用 7-Zip 逐层剥离官方安装包（tools/build_tkinter.py 的做法）。"
recover: "1) 改用 7z 解包；2) 记录解包层级与所需文件；3) 重跑 tools/build_tkinter.py 验证 sidecar 完整。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#7"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 本机 MSI 服务不可用，别依赖 .msi 安装路线

## 症状

静默安装 Python/tcl 组件时返回 0x80070643，安装目录没有产物。

## 根因

本机 Windows Installer 服务不可用；这不是脚本参数问题，重试也不会成功。

## 判据

运行 msiexec /? 或任意 .msi /quiet，看是否返回 0x80070643。

## 避免

依赖 .msi 的路线一律放弃；用 7-Zip 逐层剥离官方安装包（tools/build_tkinter.py 的做法）。

## 恢复

1) 改用 7z 解包；2) 记录解包层级与所需文件；3) 重跑 tools/build_tkinter.py 验证 sidecar 完整。

## 证据

- 仓库实测：`tools/build_tkinter.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

（`msiexec` 报 `0x80070643`），任何依赖 `.msi` 安装的路线（含 python.org 官方安装包的 `/quiet` 静默安装）都走不通，只能用 7-Zip 逐层剥离。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.007-msi-service-unavailable": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`error`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
