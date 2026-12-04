---
id: docs.pitfalls.021-ctypes-argtypes-win32
title: "ctypes 调 Win32 必须先设 argtypes"
summary: "默认 c_int 签名会在 64 位下截断句柄，报 OverflowError 或参数错误。"
type: how-to
kind: pitfall
status: active
owner: "@platform"
tier: normal
severity: high
silence: error
scope: general
topics: ["windows", "python"]
symptom: "调用 GDI/窗口 API 时报 ArgumentError: OverflowError: int too long to convert，看起来像参数传错。"
cause: "ctypes 未声明 argtypes 时按 c_int 处理，HBITMAP/HICON/HWND 这类 64 位句柄被截断。"
detect: "在 64 位进程打印句柄位宽；未设 argtypes 的调用常在高位非零时失败。"
avoid: "每个 Win32 函数先设 argtypes/restype（本项目 tools/build_exe.py::_init_gdi、capture_screen.py 都这样做）。"
recover: "1) 补 argtypes/restype；2) 重跑相关工具；3) 真机验证句柄不再溢出。"
applies_to: ["docs.walkthrough.capabilities"]
legacy_ref: "关键坑#21"
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
review_days: 365
confidence: high
related: []
---

# ctypes 调 Win32 必须先设 argtypes

## 症状

调用 GDI/窗口 API 时报 ArgumentError: OverflowError: int too long to convert，看起来像参数传错。

## 根因

ctypes 未声明 argtypes 时按 c_int 处理，HBITMAP/HICON/HWND 这类 64 位句柄被截断。

## 判据

在 64 位进程打印句柄位宽；未设 argtypes 的调用常在高位非零时失败。

## 避免

每个 Win32 函数先设 argtypes/restype（本项目 tools/build_exe.py::_init_gdi、capture_screen.py 都这样做）。

## 恢复

1) 补 argtypes/restype；2) 重跑相关工具；3) 真机验证句柄不再溢出。

## 证据

- 仓库实测：`tools/build_exe.py`
- 仓库实测：`tools/capture_screen.py`
- 外部文档：<https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getdc>
- 迁移来源：`rules/关键坑.md`（原文见下）

## 原始记录（迁移前原文）

默认签名是 `c_int`，64 位下 HBITMAP/HICON 这类句柄会被截断，报 `ArgumentError: OverflowError: int too long to convert`（看着像"参数传错"，实为没声明签名）。本项目 `tools/build_exe.py::_init_gdi` 与 `tools/capture_screen.py` 都是这个套路。

## 计数与复核

计数器不在本页，写进 `metrics/pitfalls.json`：

```json
{"docs.pitfalls.021-ctypes-argtypes-win32": {"exposure": 0, "adopted": 0, "incidents": 0, "false_positives": 0}}
```

- 严重度：`high`；静默性：`error`；适用范围：`general`
- 置信度：`high`；复核窗口：365 天

## 相关知识

- [[K-0013]]
