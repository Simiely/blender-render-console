---
id: docs.pitfalls.034-autostart-hkcu-path-check
title: "开机自启只写 HKCU，且必须识别登记项指向别处"
summary: "exe 挪窝后 Run 项仍指向旧路径，开机拉起的是另一个程序，界面却显示已开启。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: general
topics: ["windows", "process"]
symptom: "勾着「开机自动启动」，开机却没反应；注册表里是旧路径。"
cause: "Run 项存绝对路径；移动 exe 后不自动更新，登记项与当前程序不一致。"
detect: "autostart.is_current() 比对登记的绝对路径与 sys.executable；不一致即命中。"
avoid: "只写 HKCU（免提权）；is_current 能识别不一致；界面提示「登记的是别的位置，重新勾一次即刷新」。"
recover: "1) 重新勾选自启；2) 源码模式用 pythonw.exe 避免黑窗；3) 真机重启验证。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#34"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 开机自启只写 HKCU，且必须识别登记项指向别处

## 症状

勾着「开机自动启动」，开机却没反应；注册表里是旧路径。

## 根因

Run 项存绝对路径；移动 exe 后不自动更新，登记项与当前程序不一致。

## 判据

autostart.is_current() 比对登记的绝对路径与 sys.executable；不一致即命中。

## 避免

只写 HKCU（免提权）；is_current 能识别不一致；界面提示「登记的是别的位置，重新勾一次即刷新」。

## 恢复

1) 重新勾选自启；2) 源码模式用 pythonw.exe 避免黑窗；3) 真机重启验证。

## 证据

- 仓库实测：`brconsole/autostart.py`
- 仓库实测：`tests/test_autostart.py`
- 外部文档：<https://support.microsoft.com/en-us/help/179365>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

写 `HKEY_CURRENT_USER` 免提权、也只影响自己（HKLM 要管理员且影响所有用户）。但注册表存的是**绝对路径**，exe 一挪窝，开机拉起来的就变成另一个程序 —— `autostart.is_current()` 必须能比对出不一致，界面要提示"⚠ 登记的是别的位置，重新勾一次即刷新"。另外 Run 项无法指定"不弹控制台"，源码模式要用 `pythonw.exe`（否则登录后闪一个黑窗）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.034-autostart-hkcu-path-check": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0108]]
