---
id: docs.pitfalls.035-ui-switch-not-wired
title: "界面开关不通电是本项目最容易犯的 bug"
summary: "控件建了、显示了，但全项目没有一处读它，勾上/取消行为完全一样。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["gui", "testing", "architecture"]
symptom: "某个勾选项怎么点都没效果；界面截图看不出异常，单测也全绿。"
cause: "只做了展示层，没有消费方；变量名只命中生产侧（赋值/创建），没有读取分支。"
detect: "全局 grep 变量名：只命中定义处即未接线；再问「怎么从外部观察到这个开关生效」。"
avoid: "新增控件先确认消费方与可观察效果；测试断言结论，不只断言标识。"
recover: "1) 接上消费方；2) 加行为测试；3) 真窗口操作核对。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#35"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 界面开关不通电是本项目最容易犯的 bug

## 症状

某个勾选项怎么点都没效果；界面截图看不出异常，单测也全绿。

## 根因

只做了展示层，没有消费方；变量名只命中生产侧（赋值/创建），没有读取分支。

## 判据

全局 grep 变量名：只命中定义处即未接线；再问「怎么从外部观察到这个开关生效」。

## 避免

新增控件先确认消费方与可观察效果；测试断言结论，不只断言标识。

## 恢复

1) 接上消费方；2) 加行为测试；3) 真窗口操作核对。

## 证据

- 仓库实测：`brconsole/gui_app.py`
- 仓库实测：`brconsole/guimodel/form.py`
- 仓库实测：`tests/test_gui_model.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`v_auto_resume`（「启动时自动续跑未完成任务」）曾经建了、显示了，但**全项目没有一处读它** —— 勾上/取消行为完全一样，而界面截图看不出任何异常。新增控件时必做两件事：①全局搜变量名确认**有消费方**；②问自己"我怎么**从外部观察到**这个开关产生了效果"。观察不到的开关就是没接线。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.035-ui-switch-not-wired": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0121]]
