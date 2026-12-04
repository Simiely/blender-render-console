---
id: docs.pitfalls.059-output-format-depth-runtime
title: "输出格式的合法位数只能运行时实测，换格式会顺手改位数"
summary: "Cineon 只认 10 位、Iris 只认 8 位；非法位数静默忽略；只设格式不设位数会让位数随缘。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: silent
scope: version:5.2
topics: ["blender", "output", "quality"]
symptom: "选了 16 位却出 8 位图；PNG→EXR→PNG 后 PNG 变成 16 位。"
cause: "Blender 对不合法 color_depth 不抛异常也不生效；file_format 切换会保留/改变 depth。"
detect: "赋值后回读 color_depth 比对；用 tools/probe_depth.py 对 14 种格式逐个试 8/10/12/16/32。"
avoid: "下发 file_format 时一起下发推荐 color_depth；无法回读一致就 warn；模板扩展名跟随格式。"
recover: "1) 补回读与默认位数；2) 跑 probe_depth + test_driver_contract；3) 真机核对文件头。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#59"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# 输出格式的合法位数只能运行时实测，换格式会顺手改位数

## 症状

选了 16 位却出 8 位图；PNG→EXR→PNG 后 PNG 变成 16 位。

## 根因

Blender 对不合法 color_depth 不抛异常也不生效；file_format 切换会保留/改变 depth。

## 判据

赋值后回读 color_depth 比对；用 tools/probe_depth.py 对 14 种格式逐个试 8/10/12/16/32。

## 避免

下发 file_format 时一起下发推荐 color_depth；无法回读一致就 warn；模板扩展名跟随格式。

## 恢复

1) 补回读与默认位数；2) 跑 probe_depth + test_driver_contract；3) 真机核对文件头。

## 证据

- 仓库实测：`brconsole/driver.py`
- 仓库实测：`brconsole/guimodel/constants.py`
- 仓库实测：`tools/probe_depth.py`
- 仓库实测：`tests/test_driver_contract.py`
- 外部文档：<https://docs.blender.org/api/current/bpy.types.ImageFormatSettings.html>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

界面给了 14 种格式
 + 位数下拉，白名单写在 `guimodel.FORMAT_SPECS`。两条都是实测结论，不能照抄手册：
 - Blender 5.2.2 里 **Cineon 只认 10 位、Iris 只认 8 位**，而官方手册写的是 Cineon
   8/10/12/16、Iris 8/16。不合法的位数赋值**不抛异常、也不生效**（静默忽略），
   所以 `driver.apply_overrides()` 设完必须**回读 `color_depth` 比对**，对不上就 warn。
   复现：`tools/probe_depth.py`（对 14 种格式逐个试 8/10/12/16/32 并读回）。
 - **只设格式不设位数 = 位数随缘**：实测 PNG(8 位) → OPEN_EXR → PNG 之后，PNG 的
   `color_depth` 变成 16 位。所以只要下发了 `file_format`，就必须一起下发 `color_depth`
   （`FormModel.to_config` 在位数留空时自动落该格式的推荐默认）。
 - 命令行 `-F/--render-format` **没有位数参数**（`blender --help` 实测），只能走驱动脚本注入。
 - 模板扩展名与格式要对齐：`output_path_for()` 的规则是"模板自带扩展名优先"，模板写
   `.png` 却选 EXR 会写出一个名不副实的文件 —— 界面切格式时用 `retarget_extension()`
   跟着改，但只认已知图像后缀，别去猜用户的自定义命名。
 同族提醒：标题栏加了版本号之后，`applock.focus_window()` 的精确匹配会找不到**旧版本**
 实例（标题里的版本号不同）→ 双开检查形同虚设，所以它改成"精确匹配失败后按标题前缀
 枚举 `EnumWindows`"。凡是"按窗口标题找窗口"的地方，都要想到标题是会变的。
 还有一条界面侧的：格式下拉的选项文案很长（「保持工程设置（用 .blend 里的）」= 15 个
 汉字），**不能跟「设备 / 分辨率」挤在同一行** —— pack 会把宽度压到只显示小半句，
 且 Tk 的 combobox 不做省略号、单测也照不到（只有真窗口截图能看见）。现在它独占
 一行，宽度走 `fit_combobox()` 按字体实测。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.059-output-format-depth-runtime": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`silent`；适用范围：`version:5.2`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0098]]
