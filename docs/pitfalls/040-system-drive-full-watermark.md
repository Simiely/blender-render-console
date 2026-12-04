---
id: docs.pitfalls.040-system-drive-full-watermark
title: "系统盘写满会让机器卡在登录，水位要单独设高"
summary: "输出目录落在系统盘并写满，pagefile/用户配置/Temp 都写不进去，可能进不去桌面。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: general
topics: ["windows", "output"]
symptom: "渲染过夜后机器卡在登录界面或用户配置文件加载失败。"
cause: "系统盘同时承载 pagefile、用户配置文件与 Temp；写满后登录链路失败。这是少数能让机器进不去桌面的路径之一，不是唯一一条。"
detect: "检查输出目录所在盘可用空间与水印：系统盘 10 GiB、其它盘 2 GiB；低于水印应拒绝开工。"
avoid: "开工前 diskspace 预检；nearest_existing_dir 处理尚未创建的目录；取不到空间一律放行。"
recover: "1) 清理系统盘；2) 把输出改到其它盘；3) 确认 pending 未留下注定 drop 的待办。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#40"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 系统盘写满会让机器卡在登录，水位要单独设高

## 症状

渲染过夜后机器卡在登录界面或用户配置文件加载失败。

## 根因

系统盘同时承载 pagefile、用户配置文件与 Temp；写满后登录链路失败。这是少数能让机器进不去桌面的路径之一，不是唯一一条。

## 判据

检查输出目录所在盘可用空间与水印：系统盘 10 GiB、其它盘 2 GiB；低于水印应拒绝开工。

## 避免

开工前 diskspace 预检；nearest_existing_dir 处理尚未创建的目录；取不到空间一律放行。

## 恢复

1) 清理系统盘；2) 把输出改到其它盘；3) 确认 pending 未留下注定 drop 的待办。

## 证据

- 仓库实测：`brconsole/diskspace.py`
- 仓库实测：`tests/test_diskspace.py`
- 外部文档：<https://learn.microsoft.com/en-in/answers/questions/5825842/can-t-access-windows-10>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

Run 项是**登录之后**才由 Explorer 读的（而且安全模式不加载它 —— 除非值名前加 `*`，我们没加），所以自启项拦不住开机，渲染本身也不会。真正会把机器变成"进不去桌面"的是**输出目录落在系统盘并被写满** —— pagefile / 用户配置文件 / Temp 全都写不进去。判据收在 `diskspace.py`，两档都建立在确定性事实上（**不猜压缩率**）：水位线（系统盘 10 GiB、其它盘 2 GiB）拒绝开工；未压缩上界估算只提醒不拦。三条别踩的：①`shutil.disk_usage` 在 Windows 上**要求传入已存在的目录**，而输出目录常常是用户刚填、还没建的 → 先 `nearest_existing_dir()` 降级到最近的已存在祖先；②**取不到空间一律放行**（`None` 当"不知道"），拦不住的代价远小于误拦；③注入式探测函数**不能要求路径真实存在**，否则"别的盘""不存在的盘"这几条规则根本没法测。另外 `gui.on_start` 的拦截必须放在**存档之前**，否则会在存档里留一条注定 `drop` 的待办。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.040-system-drive-full-watermark": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0109]]
