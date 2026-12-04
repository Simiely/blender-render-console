---
id: docs.pitfalls.072-duplicate-method-override
title: "同一个方法定义两次，后一份静默覆盖前一份"
summary: "_apply_form_model 有两份实现，只有被覆盖的那份恢复集合勾选，改界面半天没效果。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["python", "gui"]
symptom: "切队列项时勾选框不更新，hidden_collections 被旧勾选覆盖，设置串项/丢失。"
cause: "同名方法重复定义；Python 静默采用最后一份，前一份的逻辑消失且无警告。"
detect: "python -m pyflakes 目标文件，看 redefinition of unused 警告。"
avoid: "同名方法只允许一处；合并时取功能并集；改界面前先跑 pyflakes。"
recover: "1) 合并两份实现；2) 跑 pyflakes；3) 真窗口切队列项核对。"
applies_to: ["docs.walkthrough.audit-deadcode-r1"]
legacy_ref: "关键坑#72"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 同一个方法定义两次，后一份静默覆盖前一份

## 症状

切队列项时勾选框不更新，hidden_collections 被旧勾选覆盖，设置串项/丢失。

## 根因

同名方法重复定义；Python 静默采用最后一份，前一份的逻辑消失且无警告。

## 判据

python -m pyflakes 目标文件，看 redefinition of unused 警告。

## 避免

同名方法只允许一处；合并时取功能并集；改界面前先跑 pyflakes。

## 恢复

1) 合并两份实现；2) 跑 pyflakes；3) 真窗口切队列项核对。

## 证据

- 仓库实测：`brconsole/gui_app.py`
- 仓库实测：`brconsole/ui_main.py`
- 仓库记录：`DEVELOPMENT.md`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`gui_legacy.App._apply_form_model` 曾有两份实现（964 行与 1462 行），后一份覆盖前一份，
而**只有被覆盖的那份恢复了集合勾选**。后果：切队列项时界面勾选框不更新，紧接着
`_collect_form()` 用旧勾选把快照里的 `hidden_collections` 覆盖掉 —— 表现就是
"集合设置串项/丢失"（P-17 的另一个成因，找了两轮才发现）。
发现手段：`python -m pyflakes brconsole/gui_legacy.py` 报
`redefinition of unused '_apply_form_model' from line 964`。
判据：**改界面"没效果"时先跑 pyflakes 查重复定义**；同名方法只允许一处，
合并时取"功能并集"，别只看哪份新。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.072-duplicate-method-override": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
