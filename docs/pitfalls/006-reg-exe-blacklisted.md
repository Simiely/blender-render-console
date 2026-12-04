---
id: docs.pitfalls.006-reg-exe-blacklisted
title: "reg.exe 在黑名单里，不能用注册表探测 Blender"
summary: "用 reg.exe 扫注册表找 blender.exe 会被安全策略拦截，探测直接失败。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: error
scope: project:blender-render-console
topics: ["windows", "process"]
symptom: "自动探测 Blender 安装位置时命令报错或没有任何输出，界面提示「未找到 Blender」。"
cause: "本机安全策略把 reg.exe 列入黑名单；注册表查询路线不可用，只能扫描文件系统。"
detect: "执行 reg query 观察返回码/错误；若被拒绝即确认。"
avoid: "locate.py 只做文件系统扫描（常见安装目录 + 盘符遍历），不调用 reg.exe。"
recover: "1) 改走 locate.scan_root；2) 用 test_locate.py 的假目录树回归；3) 真机确认能扫到安装目录。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#6"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# reg.exe 在黑名单里，不能用注册表探测 Blender

## 症状

自动探测 Blender 安装位置时命令报错或没有任何输出，界面提示「未找到 Blender」。

## 根因

本机安全策略把 reg.exe 列入黑名单；注册表查询路线不可用，只能扫描文件系统。

## 判据

执行 reg query 观察返回码/错误；若被拒绝即确认。

## 避免

locate.py 只做文件系统扫描（常见安装目录 + 盘符遍历），不调用 reg.exe。

## 恢复

1) 改走 locate.scan_root；2) 用 test_locate.py 的假目录树回归；3) 真机确认能扫到安装目录。

## 证据

- 仓库实测：`brconsole/locate.py`
- 仓库实测：`tests/test_locate.py`
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

不能用注册表探测 Blender 安装位置，只能扫描文件系统。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.006-reg-exe-blacklisted": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`error`；适用范围：`project:blender-render-console`
- 置信度：`high`；复核窗口：365 天
