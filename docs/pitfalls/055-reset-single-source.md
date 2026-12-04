---
id: docs.pitfalls.055-reset-single-source
title: "重置一个对象只能有一份代码，手写清单一定会漏字段"
summary: "job_start 手写重置清单漏了 9 个字段，第二次开始会显示上一轮的「已取消 · 完成 3/6 · 用时 1.9s」。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["python", "testing", "gui"]
symptom: "停止后再开始，状态栏整轮显示上一轮的取消状态与用时；单测全绿。"
cause: "__init__ 与 job_start 各写一份默认值，字段增加后只改了一处。"
detect: "对比两处赋值字段集合；或写「第二次开始」用例断言首帧状态。"
avoid: "默认值收在 ProgressModel.reset()，构造与 job_start 都调它；事件带足状态（done 等）。"
recover: "1) 收口 reset；2) 补第二次开始用例；3) 真机停止再开始核对状态栏。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#55"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 重置一个对象只能有一份代码，手写清单一定会漏字段

## 症状

停止后再开始，状态栏整轮显示上一轮的取消状态与用时；单测全绿。

## 根因

__init__ 与 job_start 各写一份默认值，字段增加后只改了一处。

## 判据

对比两处赋值字段集合；或写「第二次开始」用例断言首帧状态。

## 避免

默认值收在 ProgressModel.reset()，构造与 job_start 都调它；事件带足状态（done 等）。

## 恢复

1) 收口 reset；2) 补第二次开始用例；3) 真机停止再开始核对状态栏。

## 证据

- 仓库实测：`brconsole/guimodel/progress.py`
- 仓库实测：`tests/test_gui_model.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`guimodel.ProgressModel` 原先在 `job_start` 里手写了一份重置清单，只列了 `total/done/failed/restarts/crashes/error/phase`，漏了 `cancelled / elapsed / current_frame / stalled / eta_sec / ok / last_message`。后果不是报错，而是「停止 → 再开始」之后状态栏**整轮**都显示「已取消 · 完成 3/6 · 用时 1.9s」（1.9s 是上一轮的用时），因为 `status_text()` 里 `cancelled` 的判断排在 `running` 前面。单测全绿（没人测"第二次开始"）。
现在默认值收在 `ProgressModel.reset()`，`__init__` 与 `job_start` 都调它 —— 以后加字段不会再漏。同类信号：**只要看到"构造里赋一遍默认值、事件里再赋一遍"，就说明这份默认值迟早会漂**。
 配套的两条：① GUI 点「开始渲染」时也要先 `reset()` —— `job_start` 要等后台线程跑起来才到（中间还有建目录、读写断点的 IO），而 `_refresh` 每 80ms 就用旧模型刷一次，不复位就会"进度条跳回上一轮的百分比再归零"；② **事件必须带足状态**：`job_start` 原先只报 `total`，界面无法知道"已完成 2/6"，只能从 0 画，于是续跑看起来像"断点没加载上"——补一个 `done` 字段就解决了。判断标准：**界面需要的每个数字，事件里都得有，不能靠猜或靠后续事件补齐**。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.055-reset-single-source": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
