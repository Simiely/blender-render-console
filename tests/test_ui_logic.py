# -*- coding: utf-8 -*-
"""界面决策逻辑的纯函数单测（不碰 tkinter）。

这三块都出过真 bug（P-16 心跳假死 / P-17 集合选择被覆盖 / P-18 队列静默断链），
但原先写在 `gui_legacy.App` 里与控件纠缠，单测够不着。抽到 `guimodel` 后
按分支逐条钉住 —— 这是 v0.14.0 之后"界面逻辑可测"的第一块。
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from brconsole.guimodel import (QUEUE_FINISH, QUEUE_NEXT, QUEUE_STOP,  # noqa: E402
                                ErrorThrottle, ProgressModel,
                                fmt_secs_zh, next_queue_action,
                                output_paths, outputs_complete,
                                preferred_hidden_on_reload, prune_done_items,
                                queue_item_status, queue_plan, state_completed,
                                v2_status_lines, v2_status_segments)


def prog(**kw):
    p = ProgressModel()
    for k, v in kw.items():
        setattr(p, k, v)
    return p


class TestFmtSecsZh(unittest.TestCase):
    def test_empty_and_negative(self):
        for v in (None, "", 0, -5, "abc"):
            self.assertEqual(fmt_secs_zh(v), "—")

    def test_units(self):
        self.assertEqual(fmt_secs_zh(30), "30 秒")
        self.assertEqual(fmt_secs_zh(65), "1 分 05 秒")
        self.assertEqual(fmt_secs_zh(3600), "1 时 00 分")
        self.assertEqual(fmt_secs_zh(3661), "1 时 01 分")


class TestV2StatusLines(unittest.TestCase):
    def test_idle(self):
        line1, line2 = v2_status_lines(prog(), now=1700000000)
        self.assertEqual(line1, "就绪")
        self.assertEqual(line2, "")

    def test_running_counts_and_remaining(self):
        line1, line2 = v2_status_lines(prog(total=97, done=2), now=1700000000)
        self.assertIn("帧 2 / 97", line1)
        self.assertIn("剩余 95 帧", line1)

    def test_state_and_queue_appended(self):
        line1, _ = v2_status_lines(
            prog(total=6, done=0), state_text="断点：已完成 3/6 帧",
            queue_pos_text="队列第 1/3 项", now=1700000000)
        self.assertIn("断点：已完成 3/6 帧", line1)
        self.assertIn("队列第 1/3 项", line1)

    def test_time_line_has_ele_yu_ji(self):
        line1, line2 = v2_status_lines(
            prog(total=10, done=3, elapsed=65, per_frame=2.6, eta_sec=3600),
            now=1700000000)
        self.assertIn("已用 1 分 05 秒", line2)
        self.assertIn("单帧 2.6 秒", line2)
        self.assertIn("速度 23 帧/分", line2)     # 60/2.6 = 23.07 → 23
        self.assertIn("还剩 1 时 00 分", line2)
        self.assertIn("预计", line2)

    def test_no_eta_no_estimate(self):
        _, line2 = v2_status_lines(prog(total=10, done=1, per_frame=2.0), now=1700000000)
        self.assertNotIn("预计", line2)

    def test_zero_total_but_running_phase(self):
        # 还没拿到总帧数（读配置中）：行1 回落到"就绪"，不该显示 0/0
        line1, _ = v2_status_lines(prog(total=0, done=0), now=1700000000)
        self.assertEqual(line1, "就绪")


class TestStatusSegments(unittest.TestCase):
    """状态栏强调规则：只有「剩余 N 帧 / 还剩 X / 预计 HH:MM」突出。

    用户原话："利余32帧，还剩5分28秒 预计 15:58完成 这些小突出显示，
    其他的部分普通显示就行了。" —— 这些断言就是那句话的可执行版本。
    """

    def _emph(self, segs):
        return [t for t, e in segs if e]

    def test_running_only_key_numbers_emphasized(self):
        l1, l2 = v2_status_segments(
            prog(total=97, done=65, elapsed=328, per_frame=0.4, eta_sec=328),
            now=1700000000)
        self.assertEqual(self._emph(l1), ["剩余 32 帧"])
        self.assertEqual(len(self._emph(l2)), 2)
        self.assertTrue(self._emph(l2)[0].startswith("还剩"))
        self.assertTrue(self._emph(l2)[1].startswith("预计"))

    def test_counts_and_speed_not_emphasized(self):
        l1, l2 = v2_status_segments(
            prog(total=97, done=65, elapsed=328, per_frame=0.4, eta_sec=328),
            now=1700000000)
        plain1 = [t for t, e in l1 if not e]
        plain2 = [t for t, e in l2 if not e]
        self.assertIn("帧 65 / 97", plain1)
        self.assertTrue(any("已用" in t for t in plain2))
        self.assertTrue(any("单帧" in t for t in plain2))
        self.assertTrue(any("速度" in t for t in plain2))

    def test_state_and_queue_are_plain(self):
        l1, _ = v2_status_segments(
            prog(total=10, done=3), state_text="断点：已完成 3/6 帧",
            queue_pos_text="队列第 1/3 项", now=1700000000)
        self.assertEqual(self._emph(l1), ["剩余 7 帧"])
        self.assertIn("断点：已完成 3/6 帧", [t for t, _ in l1])
        self.assertIn("队列第 1/3 项", [t for t, _ in l1])

    def test_finished_has_no_remaining(self):
        l1, _ = v2_status_segments(prog(total=10, done=10), now=1700000000)
        self.assertNotIn("剩余", "".join(t for t, _ in l1))
        self.assertEqual(self._emph(l1), [])

    def test_idle(self):
        l1, l2 = v2_status_segments(prog(), now=1700000000)
        self.assertEqual(l1, [("就绪", False)])
        self.assertEqual(l2, [])

    def test_no_eta_no_emphasis(self):
        _, l2 = v2_status_segments(prog(total=10, done=1, per_frame=2.0),
                                   now=1700000000)
        self.assertEqual(self._emph(l2), [])

    def test_segments_and_lines_agree(self):
        """两个入口必须拼出完全一样的文字（共用一个实现）。"""
        args = (prog(total=97, done=65, elapsed=328, per_frame=0.4, eta_sec=328),)
        l1, l2 = v2_status_segments(*args, now=1700000000)
        t1, t2 = v2_status_lines(*args, now=1700000000)
        self.assertEqual("".join(t for t, _ in l1), t1)
        self.assertEqual("".join(t for t, _ in l2), t2)


class TestPreferredHiddenOnReload(unittest.TestCase):
    def test_same_blend_keeps_user_choice(self):
        got = preferred_hidden_on_reload(["A"], same_blend=True, has_ui_checks=True)
        self.assertEqual(got, ["A"])

    def test_switched_blend_uses_project_truth(self):
        self.assertIsNone(preferred_hidden_on_reload(
            ["A"], same_blend=False, has_ui_checks=True))

    def test_first_read_uses_project_truth(self):
        self.assertIsNone(preferred_hidden_on_reload(
            ["A"], same_blend=True, has_ui_checks=False))

    def test_none_current_becomes_empty_list(self):
        # 同工程且用户把勾选全恢复了：保留"空隐藏列表"是有意义的
        self.assertEqual(preferred_hidden_on_reload(
            None, same_blend=True, has_ui_checks=True), [])


class TestQueueAction(unittest.TestCase):
    def test_not_active(self):
        self.assertEqual(next_queue_action(False, 0, 3), QUEUE_STOP)

    def test_at_end(self):
        self.assertEqual(next_queue_action(True, 3, 3), QUEUE_FINISH)
        self.assertEqual(next_queue_action(True, 5, 3), QUEUE_FINISH)

    def test_has_next(self):
        self.assertEqual(next_queue_action(True, 0, 3), QUEUE_NEXT)

    def test_empty_plan(self):
        self.assertEqual(next_queue_action(True, 0, 0), QUEUE_FINISH)

    def test_item_status(self):
        self.assertEqual(queue_item_status("job_done"), "done")
        self.assertEqual(queue_item_status("job_error"), "failed")


class TestErrorThrottle(unittest.TestCase):
    def test_first_always_reports(self):
        t = ErrorThrottle(30.0, clock=lambda: 100.0)
        self.assertTrue(t.should_report("sig-a"))

    def test_same_sig_within_interval_suppressed(self):
        t = ErrorThrottle(30.0, clock=lambda: 100.0)
        t.should_report("sig-a")
        self.assertFalse(t.should_report("sig-a", now=110.0))

    def test_same_sig_after_interval_reports(self):
        t = ErrorThrottle(30.0, clock=lambda: 100.0)
        t.should_report("sig-a")
        self.assertTrue(t.should_report("sig-a", now=131.0))

    def test_different_sig_always_reports(self):
        t = ErrorThrottle(30.0, clock=lambda: 100.0)
        t.should_report("sig-a")
        self.assertTrue(t.should_report("sig-b", now=101.0))


if __name__ == "__main__":
    unittest.main()


class TestQueuePlan(unittest.TestCase):
    """「跑队列」只跑没跑完的 —— 这是用户"渲完就别再动它"的直接体现。"""

    def test_skips_done(self):
        items = [{"id": "a", "status": "done"},
                 {"id": "b", "status": "pending"},
                 {"id": "c", "status": "failed"}]
        self.assertEqual([i["id"] for i in queue_plan(items)], ["b", "c"])

    def test_missing_status_treated_as_pending(self):
        self.assertEqual(len(queue_plan([{"id": "a"}])), 1)

    def test_all_done_gives_empty(self):
        self.assertEqual(queue_plan([{"id": "a", "status": "done"}]), [])

    def test_empty_and_none(self):
        self.assertEqual(queue_plan([]), [])
        self.assertEqual(queue_plan(None), [])

    def test_order_preserved(self):
        items = [{"id": str(i), "status": "pending"} for i in range(5)]
        self.assertEqual([i["id"] for i in queue_plan(items)], list("01234"))


class TestStateCompleted(unittest.TestCase):
    """断点是"是否真跑完"的唯一可靠判据（队列状态可能停在待跑/渲染中）。"""

    def test_all_done(self):
        self.assertTrue(state_completed({"done": 97, "total": 97}))
        self.assertTrue(state_completed({"done": 98, "total": 97}))

    def test_partial_is_not_completed(self):
        self.assertFalse(state_completed({"done": 96, "total": 97}))

    def test_zero_total_is_not_completed(self):
        """没有可跑的帧不构成"已完成"，否则空任务会被标成 done。"""
        self.assertFalse(state_completed({"done": 0, "total": 0}))

    def test_none_and_empty(self):
        self.assertFalse(state_completed(None))
        self.assertFalse(state_completed({}))


class TestOutputPaths(unittest.TestCase):
    """输出路径展开 —— 判断"是否已经渲完"的依据（断点可能被清掉）。"""

    def test_zero_padding_matches_hash_count(self):
        paths = output_paths("D:/o/f_####", [1, 12, 345])
        self.assertEqual(paths, ["D:/o/f_0001.png", "D:/o/f_0012.png",
                                 "D:/o/f_0345.png"])

    def test_two_hashes_means_two_digits(self):
        self.assertEqual(output_paths("D:/o/f_##", [7]), ["D:/o/f_07.png"])

    def test_existing_extension_not_doubled(self):
        self.assertEqual(output_paths("D:/o/f_####.exr", [1], "OPEN_EXR"),
                         ["D:/o/f_0001.exr"])

    def test_extension_follows_format(self):
        self.assertTrue(output_paths("D:/o/f_####", [1], "OPEN_EXR")[0].endswith(".exr"))
        self.assertTrue(output_paths("D:/o/f_####", [1], "JPEG")[0].endswith(".jpg"))

    def test_missing_placeholder_or_frames(self):
        self.assertEqual(output_paths("D:/o/f", [1]), [])
        self.assertEqual(output_paths("D:/o/f_####", []), [])
        self.assertEqual(output_paths("", [1]), [])

    def test_unknown_format_without_extension(self):
        """认不出的格式又不带扩展名 → 不猜（返回空，绝不误判完成）。"""
        self.assertEqual(output_paths("D:/o/f_####", [1], "WEIRD_FMT"), [])


class TestOutputsComplete(unittest.TestCase):
    def _exists(self, present):
        return lambda p: p in present

    def test_all_present(self):
        paths = output_paths("D:/o/f_####", [1, 2])
        self.assertTrue(outputs_complete("D:/o/f_####", [1, 2], "PNG",
                                         exists=self._exists(set(paths))))

    def test_one_missing_is_not_complete(self):
        paths = output_paths("D:/o/f_####", [1, 2])
        self.assertFalse(outputs_complete("D:/o/f_####", [1, 2], "PNG",
                                          exists=self._exists({paths[0]})))

    def test_unexpandable_is_not_complete(self):
        self.assertFalse(outputs_complete("D:/o/f", [1]))
        self.assertFalse(outputs_complete("D:/o/f_####", []))


class TestPruneDoneItems(unittest.TestCase):
    """队列是待办清单，不是历史：渲完的项下次启动就该消失。"""

    def test_removes_only_done(self):
        items = [{"id": "a", "status": "done"},
                 {"id": "b", "status": "pending"},
                 {"id": "c", "status": "failed"},
                 {"id": "d", "status": "done"}]
        keep, removed = prune_done_items(items)
        self.assertEqual([i["id"] for i in keep], ["b", "c"])
        self.assertEqual(removed, 2)

    def test_keeps_failed_for_retry(self):
        """失败的必须留着 —— 用户修好参数还要接着跑。"""
        keep, removed = prune_done_items([{"id": "x", "status": "failed"}])
        self.assertEqual(len(keep), 1)
        self.assertEqual(removed, 0)

    def test_missing_status_counts_as_pending(self):
        keep, _ = prune_done_items([{"id": "x"}])
        self.assertEqual(len(keep), 1)

    def test_all_done_empties_queue(self):
        keep, removed = prune_done_items([{"id": "a", "status": "done"},
                                          {"id": "b", "status": "done"}])
        self.assertEqual(keep, [])
        self.assertEqual(removed, 2)

    def test_nothing_to_do(self):
        items = [{"id": "a", "status": "pending"}]
        keep, removed = prune_done_items(items)
        self.assertEqual(keep, items)
        self.assertEqual(removed, 0)

    def test_empty_and_none(self):
        self.assertEqual(prune_done_items([]), ([], 0))
        self.assertEqual(prune_done_items(None), ([], 0))

    def test_order_preserved(self):
        items = [{"id": str(i), "status": "done" if i % 2 else "pending"}
                 for i in range(6)]
        keep, removed = prune_done_items(items)
        self.assertEqual([i["id"] for i in keep], ["0", "2", "4"])
        self.assertEqual(removed, 3)
