---
id: docs.pitfalls.039-unlimited-restart-defaults
title: "一直重启要把限次参数默认成不限，但不能删掉兜底"
summary: "选了不限次数却留着正数的单帧尝试/无进展阈值，任务会在还能重试时提前结束。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: project:blender-render-console
topics: ["process", "gui"]
symptom: "选了「一直重复」，任务还是中途停止，报帧 exhausted 或 no-progress。"
cause: "限次参数与下拉语义不一致；无进展兜底是防死循环闸门，跟着变不限会无限空转。"
detect: "选「一直重复」后打印三个参数：重启与单帧应为不限，no_progress 必须仍为 3。"
avoid: "界面默认填 0，但不锁控件；无进展兜底恒 3，不跟下拉走；规则只放在界面层。"
recover: "1) 修 retry_plan；2) 跑 TestRetryChoices 的护栏用例；3) 真机 A/B 验证。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#39"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 一直重启要把限次参数默认成不限，但不能删掉兜底

## 症状

选了「一直重复」，任务还是中途停止，报帧 exhausted 或 no-progress。

## 根因

限次参数与下拉语义不一致；无进展兜底是防死循环闸门，跟着变不限会无限空转。

## 判据

选「一直重复」后打印三个参数：重启与单帧应为不限，no_progress 必须仍为 3。

## 避免

界面默认填 0，但不锁控件；无进展兜底恒 3，不跟下拉走；规则只放在界面层。

## 恢复

1) 修 retry_plan；2) 跑 TestRetryChoices 的护栏用例；3) 真机 A/B 验证。

## 证据

- 仓库实测：`brconsole/guimodel/constants.py`
- 仓库实测：`brconsole/guimodel/form.py`
- 仓库实测：`tests/test_gui_model.py`
- 仓库实测：`tools/smoke_real_blender.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

只把"重启次数"放开时，`max_frame_attempts` / `max_no_progress_rounds` 里随便留一个正数，任务就会在"其实还能接着重试"的时候结束（帧被判 `exhausted` 踢出队列、或撞上 `no_progress` 刹车）——与用户选的选项正好相反。所以界面在选中"一直重启"时把两框**默认填 `0`**。但这只是**默认值、不锁控件**：`no_progress` 是内核里唯一防死循环的闸门（`test_core.py::test_no_progress_guard_stops_unlimited_mode` 专门钉着它），锁死等于把闸门删了，卡在同一帧反复崩时会一直转到有人来停。配套单测 `test_gui_model.py::TestUnlimitedRestartDefaults`，其中 `test_user_can_put_the_guard_back` 就是防"默认值被实现成强制值"的护栏。**这条规则只放在界面层**：内核若也强制，`--max-no-progress` 会被静默忽略（"参数悄悄变了"），且 CLI 与 GUI 的语义会分叉。
**v0.8.4 起这条规则的实现点变了，但规则本身没变**：界面上那三个控件（重启下拉 + 两个数字框）合并成**一个「失败重试」下拉**，三个参数由 `guimodel.retry_plan(label)` 一次算出 —— `"一直重复，直到渲完"` → `(-1, 0, 3)`，`"3 次"` → `(3, 3, 3)`，即**选中的次数同时管重启次数与单帧尝试**。关键点是那个 3：**无进展兜底永远不跟下拉走**，因为它是"再试也没意义"的判据、不是重试次数，跟着变成不限就等于把唯一的闸门关掉。护栏单测是 `TestRetryChoices::test_no_progress_guard_never_follows_the_dropdown`（遍历每个选项，兜底都必须 == 3），另外 `test_a_number_means_the_same_number_for_every_knob` 钉住"选 N 次则两个参数都是 N"这条用户口径。
**中间踩过一版弯路（v0.8.3）值得记**：当时把用户那句"一个参数控制所有的"读成"一个布尔控三件事"，交出去一个「尽力渲完」勾选 —— 控件是少了，但丢掉了"次数"这个档次，用户要的是"我最多重试几次"，不是"我要不要尽力"。所以**控件数量是结果不是目标**：先把用户的原话复述一遍（"选 3 次，那其他的尝试也是三次"），再决定往哪个方向减。现在"三重不限"这种组合从界面上**拼不出来**（兜底恒 3），比当年给它弹警告更彻底。细节粒度（10 次、兜底 7 轮）保留在 CLI 的 `--max-restarts / --max-frame-attempts / --max-no-progress`；`retry_label_from_config()` 负责把存档里的数折成下拉文案，预设外的数（7 次）也如实显示、不折叠 —— 折叠就等于"回填一下行为变了"。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.039-unlimited-restart-defaults": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0107]]
