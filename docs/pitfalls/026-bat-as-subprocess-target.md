---
id: docs.pitfalls.026-bat-as-subprocess-target
title: ".bat 可以直接当 subprocess 的 args[0]"
summary: "CreateProcess 会自动拉起 cmd.exe，但转交路径必须用反斜杠，读计数器别用 set /p。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: error
scope: general
topics: ["windows", "process", "testing"]
symptom: "用 .bat 做「必崩启动器」时找不到路径（返回 1），或计数器多出 CR 导致判断失败。"
cause: "CreateProcess 对 .bat 走 cmd.exe 解析；正斜杠路径在 cmd 里不总能识别；set /p 会吃进行尾 CR。"
detect: "让 .bat 回显参数与退出码；检查计数器变量是否带 \\r。"
avoid: ".bat 路径用反斜杠；读计数器用 for /f \"usebackq delims=\"；退出码与参数原样传递。"
recover: "1) 改路径分隔符/读取方式；2) 用 smoke_real_blender.py 的 A/B 场景验证；3) 确认退出码透传。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#26"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# .bat 可以直接当 subprocess 的 args[0]

## 症状

用 .bat 做「必崩启动器」时找不到路径（返回 1），或计数器多出 CR 导致判断失败。

## 根因

CreateProcess 对 .bat 走 cmd.exe 解析；正斜杠路径在 cmd 里不总能识别；set /p 会吃进行尾 CR。

## 判据

让 .bat 回显参数与退出码；检查计数器变量是否带 \r。

## 避免

.bat 路径用反斜杠；读计数器用 for /f "usebackq delims="；退出码与参数原样传递。

## 恢复

1) 改路径分隔符/读取方式；2) 用 smoke_real_blender.py 的 A/B 场景验证；3) 确认退出码透传。

## 证据

- 仓库实测：`tools/smoke_real_blender.py`
- 外部文档：<https://docs.python.org/3/library/subprocess.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

（CreateProcess 会自己拉 cmd.exe），退出码与参数原样传递 —— 用来做"确定性地崩"的启动器很方便。但**转交路径必须用反斜杠**（`C:/...` 会找不到而返回 1），且批处理里读计数器别用 `set /p`（会吃进行尾 CR），要用 `for /f "usebackq delims="`。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.026-bat-as-subprocess-target": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`error`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天
