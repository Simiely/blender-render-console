---
id: docs.pitfalls.005-python-exit-code
title: "必须加 --python-exit-code 1，否则异常被吞成成功"
summary: "Blender 脚本抛异常仍返回 0，外层会把失败任务判成渲染成功。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: critical
severity: critical
silence: silent
scope: version:5.2
topics: ["blender", "cli", "process"]
symptom: "任务显示「全部完成」，输出目录却没有图；日志里只有一行被淹没的 Python traceback。"
cause: "Blender 默认不把 Python 异常映射为进程退出码，脚本失败后仍以 0 退出。"
detect: "故意让驱动脚本抛异常，检查进程退出码是否为非 0；返回 0 即命中。"
avoid: "所有 blender 调用统一带 --python-exit-code 1；外层把非 0 退出码当失败处理。"
recover: "1) 补参数；2) 用 test_core.py 的异常用例回归；3) 真机跑一个必抛异常的脚本核对退出码。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#5"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 90
confidence: high
related: []
---

# 必须加 --python-exit-code 1，否则异常被吞成成功

## 症状

任务显示「全部完成」，输出目录却没有图；日志里只有一行被淹没的 Python traceback。

## 根因

Blender 默认不把 Python 异常映射为进程退出码，脚本失败后仍以 0 退出。

## 判据

故意让驱动脚本抛异常，检查进程退出码是否为非 0；返回 0 即命中。

## 避免

所有 blender 调用统一带 --python-exit-code 1；外层把非 0 退出码当失败处理。

## 恢复

1) 补参数；2) 用 test_core.py 的异常用例回归；3) 真机跑一个必抛异常的脚本核对退出码。

## 证据

- 仓库实测：`brconsole/core.py`
- 仓库实测：`brconsole/cli.py`
- 仓库实测：`tests/test_core.py`
- 外部文档：<https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

加 `--python-exit-code 1`，否则 Blender 会吞掉脚本异常并返回 0，外层误判渲染成功。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.005-python-exit-code": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`critical`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：90 天

## 相关知识

- [[K-0094]]
