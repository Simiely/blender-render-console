---
id: docs.pitfalls.041-architecture-metrics-first-number
title: "架构结论必须由脚本量出来，第一个数字一定要怀疑"
summary: "import 解析器的候选链/一行多 from 两个 bug 都让指标「看着像回事、其实全错」。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["architecture", "testing"]
symptom: "Ca/Ce/环的数字与代码直觉不符；改了解析器后前后数字不可比。"
cause: "from .core import X 的候选链断掉会把文件级依赖并成包名；from . import a,b,c 只算第一条边。"
detect: "出表后回代码抽查若干条边；构造已知依赖的样本断言指标。"
avoid: "指标是探测器不是结论；解析器改动后重跑基线；边界检查要有反向用例，避免误报。"
recover: "1) 修解析器盲点；2) 用 test_arch_guard.py 固定；3) 重新记录基线。"
applies_to: ["docs.walkthrough.optimization-roadmap"]
legacy_ref: "关键坑#41"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 架构结论必须由脚本量出来，第一个数字一定要怀疑

## 症状

Ca/Ce/环的数字与代码直觉不符；改了解析器后前后数字不可比。

## 根因

from .core import X 的候选链断掉会把文件级依赖并成包名；from . import a,b,c 只算第一条边。

## 判据

出表后回代码抽查若干条边；构造已知依赖的样本断言指标。

## 避免

指标是探测器不是结论；解析器改动后重跑基线；边界检查要有反向用例，避免误报。

## 恢复

1) 修解析器盲点；2) 用 test_arch_guard.py 固定；3) 重新记录基线。

## 证据

- 仓库实测：`tools/arch_metrics.py`
- 仓库实测：`tools/check_boundaries.py`
- 仓库实测：`tests/test_arch_guard.py`
- 仓库实测：`tests/test_boundaries.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`tools/arch_metrics.py` 解析 import 建图算 Ca/Ce/I、环、SDP 违规。写它时连踩两个坑 —— ①`from .core import X` 的候选链断了，所有文件级依赖被**静默并成包名**；②`from . import a, b, c, d, e` 一条语句只算成了第一条边，`gui` 的 Ce 从 9 缩到 5。两次都是"数字看着挺像回事、其实全错"。所以：**指标是探测器不是结论**，出表后要回代码抽查几条边对不对。另一条同样重要 —— **规则别把正确的东西也判违规**：`check_boundaries.py` 第一版把组合根 `main.py`（天然什么都依赖）和终端适配器 `cli.py`（打印就是它的职责）报成 12 处违规，这种检查不会有人看，最后会被关掉，**误报比漏报更致命**。最后：检查脚本必须有**反向用例**（`tests/test_boundaries.py` 每条规则造违规样本断言命中 + 造合规样本断言不误报），只跑正向证明不了任何事。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.041-architecture-metrics-first-number": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0008]]
