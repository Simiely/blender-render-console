# -*- coding: utf-8 -*-
"""断点文件的路径与摘要显示。

唯一变更原因是"界面怎么告诉用户断点在哪、里面有什么"。
规则本体复用 `core.state_file_for()` / `state.JobState`，这里不另写一套。
"""

import os

from ..core import state_file_for
from ..state import JobState
from .constants import FORMAT_SPECS


def guess_state_path(output_template):
    """断点文件的默认位置。

    直接走 core 的 `state_file_for` —— **不要在这里再写一遍目录拼接规则**：
    界面拿它显示"断点：已完成 120 帧 / 清空断点"，运行时用它读写断点，
    两处规则一旦漂开，界面会说"已完成 120 帧"而实际从一开始渲（不报错，只是骗人）。
    """
    return state_file_for(output_template or "")


def state_completed(summary):
    """断点摘要是否表示"全部帧都跑完了"。

    唯一可靠判据 —— 队列项状态可能是「待跑」（直接点了开始渲染）或「渲染中」
    （程序被强杀），只有断点是渲染过程逐帧写出来的。
    `total` 为 0 时不算完成（没有可跑的东西，不构成"已完成"）。
    """
    return bool(summary and summary.get("total")
                and summary.get("done", 0) >= summary["total"])


def _has_known_ext(tail):
    """`tail` 是否已经带了图片扩展名。

    不能用 `os.path.splitext(".exr")` —— 它把 `.exr` 当成"无扩展名的隐藏文件"，
    结果 `.exr` 又被追加一次变成 `.exr.png`（v0.20.0 实测踩到）。
    """
    low = (tail or "").lower()
    return any(low.endswith("." + ext.lstrip("."))
               for _i, _d, _dd, ext in FORMAT_SPECS)


def _ext_for(file_format):
    """输出格式 → 扩展名（含点）。认不出返回 None。"""
    fmt = (file_format or "").upper()
    for ident, _depths, _default, ext in FORMAT_SPECS:
        if ident == fmt:
            return ext
    return None


def output_paths(output_template, frames, file_format="PNG"):
    """展开输出模板 → 每帧的预期文件路径；模板不可用时返回 []。

    按 Blender 的规则：`#` 的**连续个数**决定补零位数（`####` → 4 位）。
    模板没有扩展名时补上格式对应的那个（Blender 会自己加，我们得跟上）。
    只用于"判断是否已经渲完"，不参与渲染 —— 认不准就返回 []（宁可不判）。
    """
    tmpl = output_template or ""
    frames = list(frames or [])
    # 注意是 `"#" in`，不是 `"####" in`：用户把模板写成 `f_##`（2 位补零）也合法，
    # 位数由连续 `#` 的个数决定
    if not tmpl or "#" not in tmpl or not frames:
        return []
    i = tmpl.index("#")
    j = i
    while j < len(tmpl) and tmpl[j] == "#":
        j += 1
    width = j - i
    tail = tmpl[j:]
    if not _has_known_ext(tail):
        ext = _ext_for(file_format)
        if not ext:
            return []
        tail += ext if ext.startswith(".") else "." + ext
    head = tmpl[:i]
    return [head + str(int(f)).zfill(width) + tail for f in frames]


def outputs_complete(output_template, frames, file_format="PNG", exists=None):
    """全部帧的输出文件是否都已存在（判断"这任务其实渲完了"）。

    为什么需要它：断点会被清掉（用户点「清空断点」、或换机器只拷了图片），
    但图片不会 —— "图都在"才是用户心里的"渲完了"。断点缺失时用它兜底。

    **严格**：任何一帧缺失就返回 False。误判成"完成"会让用户以为跑过了，
    比漏判（显示待跑）更糟。
    """
    paths = output_paths(output_template, frames, file_format)
    if not paths:
        return False
    check = exists or os.path.exists
    try:
        return all(check(p) for p in paths)
    except OSError:
        return False


def state_summary(state_path):
    """给界面显示「断点里已完成多少帧」。文件不存在/损坏都返回 None。"""
    if not state_path or not os.path.exists(state_path):
        return None
    st = JobState.load(state_path)
    if st is None:
        return None
    return {"done": st.done_count, "total": st.total,
            "failed": len(st.failed), "frames": list(st.frames)[:20]}
