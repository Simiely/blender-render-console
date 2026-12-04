---
id: docs.pitfalls.070-file-length-not-split-signal
title: "文件太长不等于要拆分，先分清职责混乱还是历史兼容层"
summary: "gui_legacy 2332 行里约 660 行是回退兼容；近 5 个真 bug 都是接缝问题，与长度无关。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: low
silence: silent
scope: project:blender-render-console
topics: ["architecture", "process"]
symptom: "按行数硬拆成 mixin，改业务要改多处，反而破坏「业务只改一处」的约定。"
cause: "把文件长度当复杂度指标；没有先做零引用审计与 bug 归因。"
detect: "AST 零引用审计删死代码；统计近期 bug 是否集中在接缝（异常/选择/状态回填）。"
avoid: "先问「拆分能修掉哪一类已知 bug」，答不出来就别拆；真要瘦身先废弃回退路径。"
recover: "1) 撤销无收益拆分；2) 先删死代码；3) 记录架构决策。"
applies_to: ["docs.walkthrough.optimization-roadmap"]
legacy_ref: "关键坑#70"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 文件太长不等于要拆分，先分清职责混乱还是历史兼容层

## 症状

按行数硬拆成 mixin，改业务要改多处，反而破坏「业务只改一处」的约定。

## 根因

把文件长度当复杂度指标；没有先做零引用审计与 bug 归因。

## 判据

AST 零引用审计删死代码；统计近期 bug 是否集中在接缝（异常/选择/状态回填）。

## 避免

先问「拆分能修掉哪一类已知 bug」，答不出来就别拆；真要瘦身先废弃回退路径。

## 恢复

1) 撤销无收益拆分；2) 先删死代码；3) 记录架构决策。

## 证据

- 仓库记录：`docs/walkthrough/audit-deadcode-r1.md`
- 仓库实测：`tools/check_arch.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

代码体检发现
`gui_legacy.App` 88 方法/2002 行、`gui_legacy.py` 2332 行，但其中约 660 行是
`BRC_UI_LEGACY=1` 回退用的旧界面（`_build_legacy` + `QueuePanel` + 15 专属方法）。
两个界面**共用同一批业务方法**是项目核心约定（交接文档），硬拆成 mixin 会让
"改业务只改一处"失效。且近 5 个真 bug（P-15~P-19）全是"接缝"问题（异常没人接 /
选择没人接 / 状态没回填），与文件长度无关。判据：**先做 AST 零引用审计删真死代码，
再问"拆分能修掉哪一类已知 bug"——答不出来就别拆**。真要瘦身，前置条件是先废弃
回退路径，届时整块删除比搬运更划算。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.070-file-length-not-split-signal": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`low`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
