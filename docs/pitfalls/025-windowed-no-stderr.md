---
id: docs.pitfalls.025-windowed-no-stderr
title: "--windowed 的 exe 没有可用的 stderr"
summary: "界面起不来时 windowed exe 表现为进程活着但没窗口，stderr 无处可看。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: general
topics: ["packaging", "observability", "windows"]
symptom: "双击 exe 没反应，任务管理器里有进程；没有任何错误提示。"
cause: "windowed 模式不分配控制台，stdout/stderr 不可用，异常打印直接丢失。"
detect: "用 exe 触发一个启动期异常，观察是否有任何输出；同时用源码 python main.py 对比 traceback。"
avoid: "排查一律先用源码方式拿 traceback；交付只发 GUI exe，自检临时 console exe 跑完即删。"
recover: "1) 源码复现；2) 修完后重打包；3) 真机启动核对窗口。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#25"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# --windowed 的 exe 没有可用的 stderr

## 症状

双击 exe 没反应，任务管理器里有进程；没有任何错误提示。

## 根因

windowed 模式不分配控制台，stdout/stderr 不可用，异常打印直接丢失。

## 判据

用 exe 触发一个启动期异常，观察是否有任何输出；同时用源码 python main.py 对比 traceback。

## 避免

排查一律先用源码方式拿 traceback；交付只发 GUI exe，自检临时 console exe 跑完即删。

## 恢复

1) 源码复现；2) 修完后重打包；3) 真机启动核对窗口。

## 证据

- 仓库实测：`main.py`
- 仓库实测：`tools/build_exe.py`
- 外部文档：<https://pyinstaller.org/en/v6.14.0/common-issues-and-pitfalls.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

界面起不来时它表现得像"进程活着但没窗口"。排查时**用源码方式 `python main.py`** 拿 traceback；交付只含 GUI exe，不再分发 brc.exe（打包脚本自检用的临时 console exe 在 `build/_selftest/`，跑完即删）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.025-windowed-no-stderr": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0118]]
