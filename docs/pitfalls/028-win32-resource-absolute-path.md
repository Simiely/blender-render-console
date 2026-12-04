---
id: docs.pitfalls.028-win32-resource-absolute-path
title: "读 Win32 PE 资源前一律先绝对化路径"
summary: "相对路径会走 LoadLibrary 搜索序列，CWD 不一定在其中，版本资源读取静默失败。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: general
topics: ["windows", "python", "packaging"]
symptom: "exe 版本资源像没写进去；GetFileVersionInfoSizeW 返回 0 但不报错。"
cause: "Win32 资源 API 对相对路径按 LoadLibrary 搜索序列解析，当前目录不保证被搜索；失败只返回 0。"
detect: "分别用相对路径与绝对路径调用 GetFileVersionInfoSizeW，对比返回值；相对路径为 0 即命中。"
avoid: "读 PE 资源（版本/图标）的函数入口一律 os.path.abspath()，并检查返回值。"
recover: "1) 入口绝对化；2) 用 Get-Item 的 VersionInfo 复核 exe；3) 打包自检加版本断言。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#28"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 读 Win32 PE 资源前一律先绝对化路径

## 症状

exe 版本资源像没写进去；GetFileVersionInfoSizeW 返回 0 但不报错。

## 根因

Win32 资源 API 对相对路径按 LoadLibrary 搜索序列解析，当前目录不保证被搜索；失败只返回 0。

## 判据

分别用相对路径与绝对路径调用 GetFileVersionInfoSizeW，对比返回值；相对路径为 0 即命中。

## 避免

读 PE 资源（版本/图标）的函数入口一律 os.path.abspath()，并检查返回值。

## 恢复

1) 入口绝对化；2) 用 Get-Item 的 VersionInfo 复核 exe；3) 打包自检加版本断言。

## 证据

- 仓库实测：`tools/build_exe.py`
- 外部文档：<https://learn.microsoft.com/en-us/windows/win32/api/winver/nf-winver-getfileversioninfow>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`GetFileVersionInfoSizeW` 传相对路径**返回 0**（不报错），于是 `_exe_file_version()` 静默返回 `None`，现象是"版本资源没写进 exe"，实际是路径没规范化。凡是读 PE 资源（版本 / 图标）的函数，入口一律先 `os.path.abspath()`。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.028-win32-resource-absolute-path": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0110]]
