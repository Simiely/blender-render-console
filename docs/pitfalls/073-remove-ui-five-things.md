---
id: docs.pitfalls.073-remove-ui-five-things
title: "废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖"
summary: "只删实现文件，--ui 开关/恒真标记/旧测试/Pillow 依赖都还在，会让人以为还能切回。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["architecture", "process", "packaging"]
symptom: "删了旧界面仍有 --ui 参数；7 处 else 分支成死代码；requirements 还列着无人用的 Pillow。"
cause: "删除不彻底，没有按「五样东西」清单收尾。"
detect: "grep 旧名字（gui_legacy|ui_v2|--ui=|_ui_v2|uikit|view_contract），每处都要能解释为什么留。"
avoid: "按清单清理：开关/环境变量、恒真标记与 else 分支、测试 import、依赖、文档；历史 CHANGELOG 可保留。"
recover: "1) 逐项清理；2) 跑全量检查；3) 真机启动确认入口只剩一条。"
applies_to: ["docs.walkthrough.audit-deadcode-r1"]
legacy_ref: "关键坑#73"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖

## 症状

删了旧界面仍有 --ui 参数；7 处 else 分支成死代码；requirements 还列着无人用的 Pillow。

## 根因

删除不彻底，没有按「五样东西」清单收尾。

## 判据

grep 旧名字（gui_legacy|ui_v2|--ui=|_ui_v2|uikit|view_contract），每处都要能解释为什么留。

## 避免

按清单清理：开关/环境变量、恒真标记与 else 分支、测试 import、依赖、文档；历史 CHANGELOG 可保留。

## 恢复

1) 逐项清理；2) 跑全量检查；3) 真机启动确认入口只剩一条。

## 证据

- 仓库记录：`CHANGELOG.md`
- 仓库实测：`main.py`
- 仓库记录：`requirements.txt`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

v0.16.0 删两套旧界面时发现，光删实现文件不够 ——
① `main.py` 的 `--ui=` 开关和 `BRC_UI_LEGACY` 环境变量还在，会让人以为还能切回；
② `App._ui_v2` 标记只有一套界面后**恒真**，7 处 `if _ui_v2 … else 旧界面` 的 else
   分支全成死代码（其中还夹着 `lbl_state.configure` 这种旧控件操作）；
③ 3 个测试文件还在 import 已删模块；
④ `requirements.txt` 还列着 `Pillow`（唯一使用者 `uikit` 已删）。
判定方法：**删完后 grep 一次旧名字**（`gui_legacy|ui_v2|--ui=|_ui_v2|uikit|view_contract`），
命中的每一处都要能解释"为什么留"。剩下的是历史 CHANGELOG 与设计文档，那是有意保留
的记录，不算残留。同理，**不再使用的依赖必须从 requirements 移除**——
少一个依赖就少一类安装/打包失败。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.073-remove-ui-five-things": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
