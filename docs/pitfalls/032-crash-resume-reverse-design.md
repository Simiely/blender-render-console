---
id: docs.pitfalls.032-crash-resume-reverse-design
title: "崩溃后接着渲要反向设计，不能靠崩溃时打标记"
summary: "强杀/掉电来不及写文件，只有「默认要续跑、活着报结果才撤销」才可靠。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: critical
severity: critical
silence: silent
scope: project:blender-render-console
topics: ["process", "persistence"]
symptom: "被杀后重启没有自动续跑，断点文件里没有任何崩溃标记。"
cause: "进程被 taskkill /F 或掉电时没有代码执行机会，退出钩子/标记都写不下去。"
detect: "强杀渲染中的进程树，检查 pending.json 的 autoresume 是否仍为 True；重启观察是否续跑。"
avoid: "开始时默认 autoresume=True；只有用户主动停止或正常渲完才撤销/删档。"
recover: "1) 改为反向设计；2) 用 test_taskstore/test_core 回归；3) 真机强杀验证断点与续跑。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#32"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 90
confidence: high
related: []
---

# 崩溃后接着渲要反向设计，不能靠崩溃时打标记

## 症状

被杀后重启没有自动续跑，断点文件里没有任何崩溃标记。

## 根因

进程被 taskkill /F 或掉电时没有代码执行机会，退出钩子/标记都写不下去。

## 判据

强杀渲染中的进程树，检查 pending.json 的 autoresume 是否仍为 True；重启观察是否续跑。

## 避免

开始时默认 autoresume=True；只有用户主动停止或正常渲完才撤销/删档。

## 恢复

1) 改为反向设计；2) 用 test_taskstore/test_core 回归；3) 真机强杀验证断点与续跑。

## 证据

- 仓库实测：`brconsole/taskstore.py`
- 仓库实测：`brconsole/guimodel/events.py`
- 仓库实测：`tests/test_taskstore.py`
- 仓库实测：`tools/smoke_real_blender.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

进程被 `taskkill /F` 强杀或系统掉电时**根本来不及写文件**，任何"退出钩子里记一笔"的设计都是空谈。必须**反向设计**：点开始时默认置 `autoresume=True`（"要自动续跑"），只有**用户主动停止**或**正常渲完**才撤销/删档。于是崩溃 = 存档原封不动 = 下次开机自动续跑（实测：强杀后 `pending.json` 里 `autoresume` 仍是 True、断点 `created` 时间戳停留在首次启动、重启后从第 662 帧接着跑到 1550/4000）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.032-crash-resume-reverse-design": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`critical`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：90 天

## 相关知识

- [[K-0102]]
