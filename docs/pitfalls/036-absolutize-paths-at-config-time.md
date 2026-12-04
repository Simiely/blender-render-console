---
id: docs.pitfalls.036-absolutize-paths-at-config-time
title: "会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化"
summary: "开机自启进程的 CWD ≠ 用户点开始时，相对输出路径会静默渲到别处。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["windows", "persistence", "output"]
symptom: "开机续跑后产物和 .render_state.json 漂到另一个目录，续跑找不到断点从头再来。"
cause: "Run 项只规定命令行，不规定工作目录；相对路径按新进程的 CWD 解析。"
detect: "把输出模板设为相对路径，强杀后开机续跑，检查产物落点；与首次不同即命中。"
avoid: "配置诞生时即绝对化；// 前缀先按工程目录展开再 abspath，避免变成 UNC。"
recover: "1) 绝对化路径；2) 用 test_inspect/test_taskstore 回归；3) 真机自启续跑核对落点。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#36"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化

## 症状

开机续跑后产物和 .render_state.json 漂到另一个目录，续跑找不到断点从头再来。

## 根因

Run 项只规定命令行，不规定工作目录；相对路径按新进程的 CWD 解析。

## 判据

把输出模板设为相对路径，强杀后开机续跑，检查产物落点；与首次不同即命中。

## 避免

配置诞生时即绝对化；// 前缀先按工程目录展开再 abspath，避免变成 UNC。

## 恢复

1) 绝对化路径；2) 用 test_inspect/test_taskstore 回归；3) 真机自启续跑核对落点。

## 证据

- 仓库实测：`brconsole/inspect.py`
- 仓库实测：`brconsole/taskstore.py`
- 仓库实测：`tests/test_inspect.py`
- 外部文档：<https://support.microsoft.com/en-us/help/179365>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`blend` 早就 `abspath` 了，输出模板却原样留着 —— 而开机自启拉起的进程**工作目录 ≠ 用户点开始时的工作目录**（Windows 的 Run 项只规定"数据值是一条命令行"，没有任何指定工作目录的机制，见 Microsoft KB 179365）。后果不报错、只是**静默重渲**：产物和 `.render_state.json` 都漂到别处，续跑找不到断点就从头再来。`//` 前缀要先按工程目录展开再绝对化（`abspath("//out/f_####")` 会变成 `\\out\f_####` 这种 UNC 路径）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.036-absolutize-paths-at-config-time": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0100]]
