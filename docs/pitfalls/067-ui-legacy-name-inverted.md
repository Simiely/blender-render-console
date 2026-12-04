---
id: docs.pitfalls.067-ui-legacy-name-inverted
title: "--ui=legacy 里的 legacy 指的是 v2 新界面"
summary: "参数名与注释是迁移期遗留，语义与字面相反；读代码/改开关前必须真跑两个模式。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["gui", "process"]
symptom: "按注释改 --ui=legacy，实际动到的是新界面；两个模式的行为与预期相反。"
cause: "v0.13 把 v2 实现放进 gui_legacy.py，默认 ui_mode 叫 legacy 指向新界面；--ui=current 才是旧界面。"
detect: "分别跑 main.py --ui=legacy 与 --ui=current，看真实界面；不要信参数名。"
avoid: "以实跑结果为准；改名时同步 CHANGELOG、交接文档与报告。"
recover: "1) 修正注释/命名；2) 更新文档；3) 真跑两模式确认。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#67"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# --ui=legacy 里的 legacy 指的是 v2 新界面

## 症状

按注释改 --ui=legacy，实际动到的是新界面；两个模式的行为与预期相反。

## 根因

v0.13 把 v2 实现放进 gui_legacy.py，默认 ui_mode 叫 legacy 指向新界面；--ui=current 才是旧界面。

## 判据

分别跑 main.py --ui=legacy 与 --ui=current，看真实界面；不要信参数名。

## 避免

以实跑结果为准；改名时同步 CHANGELOG、交接文档与报告。

## 恢复

1) 修正注释/命名；2) 更新文档；3) 真跑两模式确认。

## 证据

- 仓库实测：`main.py`
- 仓库实测：`brconsole/ui_main.py`
- 仓库记录：`CHANGELOG.md`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

v0.13.0 把 v2 界面实现放进 `gui_legacy.py`（沿用 0.9.1 界面那套文件名），
`main.py` 的 `ui_mode()` 默认值就叫 `legacy`，指向 `brconsole/gui_legacy.py` =
**v2 新界面**（`design/mockup_v9.html` 的实现）；而 `--ui=current` 指向
`brconsole/gui/` 包 = 迁移前的三栏旧界面。原注释写"默认 legacy（0.9.1 单页界面）"
与实际行为完全相反，是迁移期（目标是把界面搬回 0.9.1）留下的措辞，重构后没同步。
判据：**阅读/修改界面开关时先跑一次 `main.py --ui=legacy` 和 `--ui=current` 看真实界面，
不要信参数名或注释里的字面意思**。后续版本若改名，须同步 CHANGELOG、交接文档与本报告。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.067-ui-legacy-name-inverted": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
