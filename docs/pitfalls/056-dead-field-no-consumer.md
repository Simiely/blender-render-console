---
id: docs.pitfalls.056-dead-field-no-consumer
title: "上游算出来、下游没人接就是死字段"
summary: "scene_ok 只命中生产侧，无效场景继续渲错图，界面报全部完成，存档被删。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: critical
severity: critical
silence: silent
scope: project:blender-render-console
topics: ["architecture", "testing"]
symptom: "用户拿到一整套错场景的图，且没有任何提示；433 条测试全绿。"
cause: "grep 字段只命中 driver.py 两处，core/界面没有消费方；测试只断言 scene 透传，不断言 scene_ok 的结论。"
detect: "新字段 grep 消费者；只命中生产侧即死字段；测试要断言「scene_ok=False 会导致什么」。"
avoid: "上下游一起接线；测试断言结论而非标识；界面日志写实际场景。"
recover: "1) 在 _handle_json 消费 scene_ok；2) False 时 cancel 并 raise；3) 补端到端用例。"
applies_to: ["docs.walkthrough.audit-deadcode-r1"]
legacy_ref: "关键坑#56"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 90
confidence: high
related: []
---

# 上游算出来、下游没人接就是死字段

## 症状

用户拿到一整套错场景的图，且没有任何提示；433 条测试全绿。

## 根因

grep 字段只命中 driver.py 两处，core/界面没有消费方；测试只断言 scene 透传，不断言 scene_ok 的结论。

## 判据

新字段 grep 消费者；只命中生产侧即死字段；测试要断言「scene_ok=False 会导致什么」。

## 避免

上下游一起接线；测试断言结论而非标识；界面日志写实际场景。

## 恢复

1) 在 _handle_json 消费 scene_ok；2) False 时 cancel 并 raise；3) 补端到端用例。

## 证据

- 仓库实测：`brconsole/driver.py`
- 仓库实测：`brconsole/core.py`
- 仓库实测：`tests/test_core.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`driver.activate_scene()` 做了回读校验并给出 `scene_ok`（docstring 还写着"外层还能据此把实际场景名写进日志"），而 `core._handle_json` 的 `start` 分支只转了 `scene / scene_requested`，`scene_ok` 到此终止 —— `grep -rn scene_ok brconsole/` 只命中 `driver.py` 两处。后面那条链一路滑到底：Blender 遇到不存在的场景照常渲默认场景、**退出码 0** → 界面报「全部完成」→ `settle_task_action` 把 `pending.json` 删掉。用户拿到一整套错图，连"那批图是错的"都无从知道（那行 `warn` 混在默认开启的原生输出里）。**433 条测试全绿照不到它**，因为 `test_scene_survives_to_event_stream` 只断言 `scene` 透传、不断言 `scene_ok`。
现在的处理：`scene_ok is False` → 先 `self.cancel()`（杀子进程，别留一个还在渲错场景的 Blender 在后台）再 `raise`，由 `run()` 收成 `job_error`，存档走 `stop` 分支保留。
自查两条：① 新加一个字段/布尔，就 grep 一遍它的**消费者**，只命中生产侧等于没做（坑 35「开关不通电」的同族）；② 测试要断言**结论**（`scene_ok=False` 会导致什么），不能只断言**标识**（`scene` 传过去了）—— 只测"数据流过"的测试会给假绿灯。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.056-dead-field-no-consumer": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`critical`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：90 天

## 相关知识

- [[K-0121]]
