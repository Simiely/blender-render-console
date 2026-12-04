---
id: docs.pitfalls.052-ttk-image-gc
title: "ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来"
summary: "复选框尺寸还在、不报错，但一个像素都不画；只有截图能发现。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: medium
silence: silent
scope: general
topics: ["tkinter", "gui"]
symptom: "界面上复选框凭空消失；reqwidth 量出来仍正常，日志无异常。"
cause: "element_create 只把 Tcl 图像名记进元素；Python PhotoImage 无人引用即被回收，Tcl 图像随之删除。"
detect: "构造后强制 gc.collect()，再截图/检查元素是否还有像素；引用只挂在局部 Style 上会复现。"
avoid: "图片引用挂在模块级持有者（theme._IMAGE_REFS），生命周期长于调用栈；iconphoto/Label/Canvas 同理。"
recover: "1) 改模块级引用；2) 用 TestIndicatorImagesAreKeptAlive 回归；3) 真窗口截图确认。"
applies_to: ["docs.walkthrough.report-r2"]
legacy_ref: "关键坑#52"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来

## 症状

界面上复选框凭空消失；reqwidth 量出来仍正常，日志无异常。

## 根因

element_create 只把 Tcl 图像名记进元素；Python PhotoImage 无人引用即被回收，Tcl 图像随之删除。

## 判据

构造后强制 gc.collect()，再截图/检查元素是否还有像素；引用只挂在局部 Style 上会复现。

## 避免

图片引用挂在模块级持有者（theme._IMAGE_REFS），生命周期长于调用栈；iconphoto/Label/Canvas 同理。

## 恢复

1) 改模块级引用；2) 用 TestIndicatorImagesAreKeptAlive 回归；3) 真窗口截图确认。

## 证据

- 仓库实测：`brconsole/theme.py`
- 仓库实测：`tests/test_theme.py`
- 外部文档：<https://docs.python.org/3/library/tkinter.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

`style.element_create(name, "image", img_off, ("selected", img_on))` 只把 Tcl 侧的图像名记进元素，Python 的 `PhotoImage` 谁都不引用就会被回收、Tcl 图像随之 `image delete`。此时元素**照旧占着 13px 的位置**，但一个像素都不画 —— 界面上表现为"复选框凭空消失"，`reqwidth` 量出来还是正常的 19px，日志里一个字都没有。堆栈里看不出任何异常，只有截图能发现。
接住引用的地方也踩过：最初写 `style._brc_check_images = (on, off)`，而调用方 `run_gui()` 里是裸的 `theme.apply(root)` —— **返回值没人接**，`ttk.Style` 实例出了函数就被回收，图片跟着没。现在引用挂在模块级的 `theme._IMAGE_REFS`，不依赖调用方是否留着 `Style`；`tests/test_theme.py::TestIndicatorImagesAreKeptAlive` 用替身把这条锁住（断言"图片只挂在 style 上"会失败）。
教训：**任何交给 Tk 的图片，引用都要有明确的、比调用栈活得久的持有者**。同类陷阱还有 `root.iconphoto`、`Label(image=...)`、`Canvas.create_image`。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.052-ttk-image-gc": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`medium`；静默性：`silent`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0012]]
