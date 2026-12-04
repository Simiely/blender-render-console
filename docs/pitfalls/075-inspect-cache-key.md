---
id: docs.pitfalls.075-inspect-cache-key
title: "读配置缓存不能只比 mtime，必须加 size 与工具路径"
summary: "解压覆盖保留时间戳、同名替换同秒、换 Blender 版本都会让旧缓存继续命中。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: project:blender-render-console
topics: ["persistence", "python"]
symptom: "工程内容已变，读配置仍返回旧引擎/采样；或换了 Blender 版本仍读上一版结果。"
cause: "失效判据只有 mtime；外部输入变化没进缓存键。"
detect: "覆盖文件但保留 mtime、或换 blender 路径后重读，检查是否仍 from_cache。"
avoid: "缓存键 = mtime(ns) + size + blender 绝对路径 + 缓存版本；失败结果绝不入缓存；强制重读也要回写。"
recover: "1) 扩缓存键；2) 清旧缓存；3) 用 test_inspect_cache.py 回归。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#75"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 读配置缓存不能只比 mtime，必须加 size 与工具路径

## 症状

工程内容已变，读配置仍返回旧引擎/采样；或换了 Blender 版本仍读上一版结果。

## 根因

失效判据只有 mtime；外部输入变化没进缓存键。

## 判据

覆盖文件但保留 mtime、或换 blender 路径后重读，检查是否仍 from_cache。

## 避免

缓存键 = mtime(ns) + size + blender 绝对路径 + 缓存版本；失败结果绝不入缓存；强制重读也要回写。

## 恢复

1) 扩缓存键；2) 清旧缓存；3) 用 test_inspect_cache.py 回归。

## 证据

- 仓库实测：`brconsole/inspect.py`
- 仓库实测：`tests/test_inspect_cache.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

v0.17.0 给
`inspect.read_blend_info` 加缓存时，失效判据定为"mtime(ns) + size + blender 绝对路径
+ 缓存版本"。只比 mtime 会在两种真实场景下读到旧配置：①解压/同步工具覆盖了文件但
保留原时间戳；②工程被同名替换成不同内容却碰巧同一秒。不认 blender 路径则"换了
Blender 版本仍返回上一版读到的引擎/采样"。
另外两条铁律：**失败结果绝不入缓存**（否则一次读取失败会永久返回失败）、
**强制重读也要回写缓存**（否则用户点了重读，下次自动读又回到旧值）。
判据：缓存键里凡是"影响结果的外部输入"都必须进去；宁可多失效，不可读到旧值。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.075-inspect-cache-key": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
