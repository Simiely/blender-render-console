---
id: docs.pitfalls.049-int-or-default-zero
title: "int(x or 1) 会把有意义的 0 当成没填"
summary: "步长写 int(step or 1)，--step 0 被静默当成 1，方向恰好相反且不报错。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["python", "cli", "gui"]
symptom: "用户写「每 5 帧」或 0（不限）却得到每帧都渲；界面与 CLI 行为不一致。"
cause: "or 把 0/空串/None 一视同仁；而 0 在步长/不限语义里是有效值。"
detect: "传 0 给参数，打印解析结果；变成 1 即命中。"
avoid: "显式判 None/空串，再单独校验下界；不要用 x if x else default 处理有语义的 0。"
recover: "1) 改解析；2) 补 0 值用例；3) 跑 CLI/GUI 两条入口回归。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#49"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# int(x or 1) 会把有意义的 0 当成没填

## 症状

用户写「每 5 帧」或 0（不限）却得到每帧都渲；界面与 CLI 行为不一致。

## 根因

or 把 0/空串/None 一视同仁；而 0 在步长/不限语义里是有效值。

## 判据

传 0 给参数，打印解析结果；变成 1 即命中。

## 避免

显式判 None/空串，再单独校验下界；不要用 x if x else default 处理有语义的 0。

## 恢复

1) 改解析；2) 补 0 值用例；3) 跑 CLI/GUI 两条入口回归。

## 证据

- 仓库实测：`brconsole/core.py`
- 仓库实测：`brconsole/guimodel/frames.py`
- 仓库实测：`tests/test_gui_model.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

步长写 `int(step or 1)`，于是 `--step 0` / `步长=0` 被静默当成 1 ——"我明明写了每 5 帧"变成每帧都渲，方向恰好相反且不报错。凡是 `0` 有语义（不限、不启用）的数值参数，一律显式判 `None`/空串，再单独校验下界。同族写法 `x if x else default` 也一样危险。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.049-int-or-default-zero": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0010]]
