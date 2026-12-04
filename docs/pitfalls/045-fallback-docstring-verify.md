---
id: docs.pitfalls.045-fallback-docstring-verify
title: "兜底类的文档承诺要对照实现验一遍，并连着下一个环节"
summary: "docstring 说「坏了宁可从头来」，但类型转换在 try 外；blend: null 能过 load 死在下一环。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["testing", "persistence", "observability"]
symptom: "状态文件损坏时开机认领静默失效；windowed 版没有 stderr，连日志都没有。"
cause: "兜底只覆盖解析异常，没覆盖字段类型；坏数据通过 load 后在 os.path.abspath(None) 炸掉。"
detect: "用「合法 JSON + 错误字段值」测 load；再走一遍调用方，确认不会在下一环抛异常。"
avoid: "无人值守路径整段兜异常并留日志；兜底测试要覆盖类型错误与 None。"
recover: "1) 修 load 的类型校验；2) 在开机认领路径加兜底日志；3) 用 test_state.py 回归。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#45"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 兜底类的文档承诺要对照实现验一遍，并连着下一个环节

## 症状

状态文件损坏时开机认领静默失效；windowed 版没有 stderr，连日志都没有。

## 根因

兜底只覆盖解析异常，没覆盖字段类型；坏数据通过 load 后在 os.path.abspath(None) 炸掉。

## 判据

用「合法 JSON + 错误字段值」测 load；再走一遍调用方，确认不会在下一环抛异常。

## 避免

无人值守路径整段兜异常并留日志；兜底测试要覆盖类型错误与 None。

## 恢复

1) 修 load 的类型校验；2) 在开机认领路径加兜底日志；3) 用 test_state.py 回归。

## 证据

- 仓库实测：`brconsole/state.py`
- 仓库实测：`tests/test_state.py`
- 仓库实测：`brconsole/gui_app.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`state.load` 的 docstring 写"状态文件坏了宁可从头来"，但类型转换写在 try 外面 —— 一半的坏文件照样抛异常；更隐蔽的是 `blend: null` 这类**能通过 load、死在下一个环节**的坏数据（`os.path.abspath(None)` 抛 TypeError），炸的位置在开机认领这条无人值守路径上，窗口版 stderr 无处可去，现象是"功能静默失效"。对策：① 写完兜底逻辑，用"**合法 JSON + 错误字段值**"实测一遍（只测半个文件这种老Case测不出）；② 无人值守路径（`root.after` 拉起的回调）必须整段兜住并**留下日志** —— 那种场景下日志是唯一的线索。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.045-fallback-docstring-verify": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0016]]
