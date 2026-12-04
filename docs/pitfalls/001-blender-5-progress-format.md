---
id: docs.pitfalls.001-blender-5-progress-format
title: "Blender 5.2 的进度输出格式与 4.x 完全不同"
summary: "照抄 4.x 的 Fra/Mem/Remaining 正则，在 5.2 上匹配不到任何行，进度与 ETA 全部失效。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: version:5.2
topics: ["blender", "observability", "cli"]
symptom: "进度条一直停在 0，ETA 显示「尚无样本」，但 Blender 实际在正常渲染并落盘。"
cause: "5.2 的进度行是「时间前缀 + render | Fra: N | Mem: … | Sample n/m」，与 4.x 的 Fra/Mem/Time/Remaining 布局不同；旧正则没有匹配机会，解析器静默返回空结果。"
detect: "跑 tools/probe_render.py 生成 probes/*.log，用解析器逐行断言至少命中 frame_start / sample / frame_done 三类事件；新版本 Blender 先更新样本再改正则。"
avoid: "任何解析改动先对照 probes/ 的真实样本写用例；不要凭网上 4.x 日志写正则。"
recover: "1) 用 probes/probe_cycles.log 复现；2) 修 parser 正则；3) 跑 tests/test_parser.py；4) 真机冒烟确认进度实时刷新。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#1"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
triggers: ["when_writing: 修改 Blender 进度解析或正则"]
related: []
---

# Blender 5.2 的进度输出格式与 4.x 完全不同

## 症状

进度条一直停在 0，ETA 显示「尚无样本」，但 Blender 实际在正常渲染并落盘。

## 根因

5.2 的进度行是「时间前缀 + render | Fra: N | Mem: … | Sample n/m」，与 4.x 的 Fra/Mem/Time/Remaining 布局不同；旧正则没有匹配机会，解析器静默返回空结果。

## 判据

跑 tools/probe_render.py 生成 probes/*.log，用解析器逐行断言至少命中 frame_start / sample / frame_done 三类事件；新版本 Blender 先更新样本再改正则。

## 避免

任何解析改动先对照 probes/ 的真实样本写用例；不要凭网上 4.x 日志写正则。

## 恢复

1) 用 probes/probe_cycles.log 复现；2) 修 parser 正则；3) 跑 tests/test_parser.py；4) 真机冒烟确认进度实时刷新。

## 证据

- 仓库记录：`probes/probe_cycles.log`
- 仓库记录：`probes/probe_eevee.log`
- 仓库实测：`brconsole/parser.py`
- 仓库实测：`tools/probe_render.py`
- 外部文档：<https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

5.2 是 `00:03.906  render | Fra: 4 | Mem: 6M | Sample 24/24` 这种带时间前缀的行；网上 4.x 的 `Fra:1 Mem:... | Time:... | Remaining:... | Scene, View Layer` 正则**匹配不到任何东西**。任何解析改动都必须先跑 `tools/probe_render.py` 对照 `probes/` 里的真实样本。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.001-blender-5-progress-format": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0091]]
