---
id: docs.pitfalls.017-pyinstaller-source-not-on-disk
title: "打包后 .py 源码不在磁盘上"
summary: "PyInstaller 把模块收进 PYZ，_MEIPASS/brconsole/driver.py 不存在，读源码注入会失败。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: error
scope: general
topics: ["packaging", "python"]
symptom: "源码方式正常，打包后运行报文件不存在（读 driver.py 时）。"
cause: "PyInstaller 只把数据文件落到 _MEIPASS，.py 模块在 PYZ 归档里；open 源码路径必然失败。"
detect: "打包后检查 _MEIPASS 下是否存在目标 .py；或用 exe 跑读源码的功能。"
avoid: "需要注入的脚本当数据文件另带一份（_brc/py/driver.py），运行时从数据目录读。"
recover: "1) 在 spec 里加 datas；2) 改读取路径到数据目录；3) 跑打包自检确认。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#17"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 打包后 .py 源码不在磁盘上

## 症状

源码方式正常，打包后运行报文件不存在（读 driver.py 时）。

## 根因

PyInstaller 只把数据文件落到 _MEIPASS，.py 模块在 PYZ 归档里；open 源码路径必然失败。

## 判据

打包后检查 _MEIPASS 下是否存在目标 .py；或用 exe 跑读源码的功能。

## 避免

需要注入的脚本当数据文件另带一份（_brc/py/driver.py），运行时从数据目录读。

## 恢复

1) 在 spec 里加 datas；2) 改读取路径到数据目录；3) 跑打包自检确认。

## 证据

- 仓库实测：`tools/build_exe.py`
- 仓库实测：`brconsole/core.py`
- 外部文档：<https://pyinstaller.org/en/v6.22.0/spec-files.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

PyInstaller 把模块收进 PYZ 归档，`_MEIPASS/brconsole/driver.py` **不存在**（只有数据文件才落地）。所以"读自己的源码来注入"必须把那份 `.py` 当**数据文件**另带一份（本项目放 `_brc/py/driver.py`，见 `core.read_driver_source`）。`inspect.py` 因为把脚本写成字符串字面量才幸免。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.017-pyinstaller-source-not-on-disk": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`error`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0115]]
