---
id: docs.pitfalls.009-output-path-hash-replacement
title: "输出路径必须自己替换 ####，两边都不能交给 Blender"
summary: "write_still 不替换 ####，帧号路径方法会重复追加帧号，最终多帧互相覆盖。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: critical
severity: critical
silence: silent
scope: version:5.2
topics: ["blender", "output", "rendering"]
symptom: "渲染 6 帧只得到一个名为 f_####.png 的文件，或出现 f_00010001.png 这类奇怪文件名。"
cause: "bpy.ops.render.render(write_still=True) 不展开 ####；scene.render.frame_path(frame=f) 在模板无 # 时会再追加帧号。两条路径都不能直接用于批量输出。"
detect: "用 3 帧渲染到 f_####.png，检查目录里是否出现字面量 #### 或重复帧号。"
avoid: "driver.output_path_for() 手动替换 ####、补扩展名并设 use_file_extension=False；渲染后 os.path.exists 复核每一帧。"
recover: "1) 改用 output_path_for；2) 清理错误命名产物；3) 用 test_driver_contract.py 与真机冒烟核对文件名。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#9"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 90
confidence: high
related: []
---

# 输出路径必须自己替换 ####，两边都不能交给 Blender

## 症状

渲染 6 帧只得到一个名为 f_####.png 的文件，或出现 f_00010001.png 这类奇怪文件名。

## 根因

bpy.ops.render.render(write_still=True) 不展开 ####；scene.render.frame_path(frame=f) 在模板无 # 时会再追加帧号。两条路径都不能直接用于批量输出。

## 判据

用 3 帧渲染到 f_####.png，检查目录里是否出现字面量 #### 或重复帧号。

## 避免

driver.output_path_for() 手动替换 ####、补扩展名并设 use_file_extension=False；渲染后 os.path.exists 复核每一帧。

## 恢复

1) 改用 output_path_for；2) 清理错误命名产物；3) 用 test_driver_contract.py 与真机冒烟核对文件名。

## 证据

- 仓库实测：`brconsole/driver.py`
- 仓库实测：`tests/test_driver_contract.py`
- 仓库记录：`probes/probe_cycles.log`
- 外部文档：<https://docs.blender.org/api/current/bpy.types.RenderSettings.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`bpy.ops.render.render(write_still=True)` **不替换** `####`（实测写出一个真叫 `f_####.png` 的文件，6 帧互相覆盖）；而 `scene.render.frame_path(frame=f)` 在 filepath 里没有 `#` 时会**再追加一次帧号**，给出 `f_00010001.png`。现在的做法：`driver.output_path_for()` 手动替换 + 手动补扩展名 + `use_file_extension=False`，渲染后再 `os.path.exists` 复核。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.009-output-path-hash-replacement": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`critical`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：90 天

## 相关知识

- [[K-0095]]
