---
id: docs.pitfalls.058-payload-priority-rule
title: "一个结果载荷被多处解释，必须写下谁优先"
summary: "ok 与 cancelled 可同时为真，存档/状态栏/通知/关机各自解释，结局互相矛盾。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["architecture", "process"]
symptom: "图全渲完了，状态栏说已取消、通知说已取消、关机动作不执行。"
cause: "payload 两个字段分别计算、互不约束，下游各读一个。"
detect: "构造最后一帧完成同一瞬间取消，检查四个出口的文案与动作是否一致。"
avoid: "统一口径「ok 优先」；status_text/通知标题/CLI 结语/aftermath_plan 一处不落，并写注释 + 双向单测。"
recover: "1) 统一判断；2) 加并发真值用例；3) 真机模拟同瞬间停止。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#58"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 一个结果载荷被多处解释，必须写下谁优先

## 症状

图全渲完了，状态栏说已取消、通知说已取消、关机动作不执行。

## 根因

payload 两个字段分别计算、互不约束，下游各读一个。

## 判据

构造最后一帧完成同一瞬间取消，检查四个出口的文案与动作是否一致。

## 避免

统一口径「ok 优先」；status_text/通知标题/CLI 结语/aftermath_plan 一处不落，并写注释 + 双向单测。

## 恢复

1) 统一判断；2) 加并发真值用例；3) 真机模拟同瞬间停止。

## 证据

- 仓库实测：`brconsole/guimodel/events.py`
- 仓库实测：`brconsole/cli.py`
- 仓库实测：`tests/test_gui_model.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`job_done` 同时带 `ok`（帧全在 `done` 里）和 `cancelled`（收到过取消请求），两个值在 `core` 里分别算、互不约束。最后一帧渲完的**同一瞬间**点停止，两者同时为真，于是四处下游各解释一遍：存档按 `ok` 删了、状态栏按 `cancelled` 说「已取消 · 完成 6/6」、通知标题说「渲染已取消」、`aftermath_plan` 因 `cancelled` 让用户选好的「渲完关机」**不执行**（图全渲完了，机器开了一夜）。
统一口径是「**`ok` 优先**：渲完了就是完成了」，`status_text` / 通知标题 / CLI 结语 / `aftermath_plan` 一处不落（`settle_task_action` 本来就按 `ok` 判，别去改它）。
判断标准：**同一个状态被 ≥2 个出口读，就必须有一句"谁优先"写在代码里**（注释 + 单测双向），不能靠"反正平常不会同时为真"。同类信号：`if A: ... elif B: ...` 里的 A/B 若可能同时成立，就要问一句"这种时候该走哪支"。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.058-payload-priority-rule": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0122]]
