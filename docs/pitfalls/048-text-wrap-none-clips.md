---
id: docs.pitfalls.048-text-wrap-none-clips
title: "wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行"
summary: "Windows 路径动辄上百字符，出错时最关键的那一行往往正好被裁掉。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: general
topics: ["tkinter", "gui"]
symptom: "日志里看不到完整错误行，横向也没有滚动条；复制出来却是完整的。"
cause: "wrap=none 不换行，超宽内容被视口裁掉；只有竖向滚动条无法横向查看。"
detect: "在 420px 宽下写入长路径，数显示行数；none 模式只有 1 行即命中。"
avoid: "日志区用 wrap='word'（对超长 token 也会断）；Label 用 wraplength 并随容器宽度更新。"
recover: "1) 改 wrap；2) 真窗口截图核对；3) 用长路径样本回归。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#48"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行

## 症状

日志里看不到完整错误行，横向也没有滚动条；复制出来却是完整的。

## 根因

wrap=none 不换行，超宽内容被视口裁掉；只有竖向滚动条无法横向查看。

## 判据

在 420px 宽下写入长路径，数显示行数；none 模式只有 1 行即命中。

## 避免

日志区用 wrap='word'（对超长 token 也会断）；Label 用 wraplength 并随容器宽度更新。

## 恢复

1) 改 wrap；2) 真窗口截图核对；3) 用长路径样本回归。

## 证据

- 仓库实测：`brconsole/ui_main.py`
- 外部文档：<https://docs.python.org/3/library/tkinter.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

日志区原来就是这样，而 Windows 路径动辄上百字符 —— 出错时最关键的那一行往往正好是被裁掉的那一行。改 `wrap="word"` 前先实测过才知道它够不够：本机 `tmp_probe/probe_wrap.py` 对 none/word/char 三种模式量了"显示行数"（420px 宽下 3 段文字：none=3 行＝没换行，word=5、char=5＝都换行了），也就是 **`word` 对超长的单个 token（路径）同样会在边界处断开**，不必退到 `char`。同一类问题在 Label 上是另一个开关：`wraplength`，且要跟着容器宽度动态设（`<Configure>` + `max(320, e.width-8)`）。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.048-text-wrap-none-clips": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0114]]
