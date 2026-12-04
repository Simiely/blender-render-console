---
id: docs.pitfalls.062-demo-must-not-touch-real-store
title: "demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任"
summary: "demo 用 python.exe 当假 Blender 并写真实 queue.json，用户之后把 .blend 当脚本执行。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: critical
severity: critical
silence: silent
scope: project:blender-render-console
topics: ["testing", "persistence"]
symptom: "读取工程配置/渲染时报 SyntaxError: Non-UTF-8 或 NameError: BLENDER；实际在跑 python.exe。"
cause: "demo 未重定向存档目录，假 Blender 路径泄漏进用户队列；回填时没有可执行路径校验。"
detect: "跑 --demo 后检查真实 queue.json/pending.json 是否被改写；检查存档里的 blender_exe 文件名。"
avoid: "demo/自检先设 BRC_STORE_DIR 隔离；回读路径用 _plausible_blender() 把关；涉及子进程的功能真机跑一次。"
recover: "1) 清污染存档；2) 加隔离与校验；3) 用隔离目录重跑 demo 验证。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#62"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 90
confidence: high
related: []
---

# demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任

## 症状

读取工程配置/渲染时报 SyntaxError: Non-UTF-8 或 NameError: BLENDER；实际在跑 python.exe。

## 根因

demo 未重定向存档目录，假 Blender 路径泄漏进用户队列；回填时没有可执行路径校验。

## 判据

跑 --demo 后检查真实 queue.json/pending.json 是否被改写；检查存档里的 blender_exe 文件名。

## 避免

demo/自检先设 BRC_STORE_DIR 隔离；回读路径用 _plausible_blender() 把关；涉及子进程的功能真机跑一次。

## 恢复

1) 清污染存档；2) 加隔离与校验；3) 用隔离目录重跑 demo 验证。

## 证据

- 仓库实测：`brconsole/taskstore.py`
- 仓库实测：`brconsole/gui_app.py`
- 仓库实测：`tests/test_taskstore.py`
- 仓库实测：`tools/smoke_real_blender.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

v0.11.0 两连坑，真实用户踩了：demo 自检用 `sys.executable`（python.exe）当假 Blender，
而 `_setup_demo` 又直接 `queue_store.save/add` 写**真实的 queue.json** —— demo 项连同
`blender_exe=python.exe` 泄漏进用户存档；用户选中该队列项时 `_apply_form_model` 把
路径回填进界面，之后所有「读取工程配置/渲染」都变成 `python.exe -b 工程.blend`，
**.blend 被当 Python 脚本执行**（`SyntaxError: Non-UTF-8 '\xb5'` / `NameError: BLENDER`），
看起来像"读取功能坏了"，实际是路径被污染。三条对策（都已落地）：
- 存档目录支持 `BRC_STORE_DIR` 整体重定向（`taskstore.store_dir()`），demo/自检
  一律先设它再碰任何存档 —— queue.json 与 pending.json 全隔离；
- 存档里回读的 `blender_exe` 用 `_plausible_blender()`（文件名须含 blender）把关，
  不像就当没有、重新探测；读取与渲染启动前同样校验；
- demo/假 Blender 测试**测不出**这类问题（假程序不挑参数、永远"成功"）——涉及起
  子进程的功能必须真机跑一次（本仓库留了 `tools/smoke_real_blender.py` 这类真机冒烟）。
判据一句话：**凡是往用户数据区写的代码，先问"demo/测试会不会也走这条路"；凡是
从存档读回的可执行路径，先问"它真的是我以为的那个程序吗"。**

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.062-demo-must-not-touch-real-store": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`critical`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：90 天
