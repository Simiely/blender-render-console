# -*- coding: utf-8 -*-
"""读配置缓存的单测（mock 掉 Blender，不真起进程）。

P1-4 的做法：同一工程 + 同一 blender + 文件未改动 → 秒回；否则照旧读。
失效判据必须含 mtime(ns) **和** size —— 只比 mtime 会在"解压覆盖但保留时间戳"
的场景下读到旧配置，那正是最容易被误认为"程序记错了"的故障。
"""

import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from brconsole import inspect as insp                    # noqa: E402


class FakeProc(object):
    def __init__(self, payload):
        self.stdout = (insp.MARK + json.dumps(payload) + "\n").encode("utf-8")


class Base(unittest.TestCase):
    def setUp(self):
        self._old = os.environ.get("BRC_APP_DIR")
        self.tmp = tempfile.mkdtemp(prefix="brc-inspect-cache-")
        os.environ["BRC_APP_DIR"] = self.tmp
        self.blend = os.path.join(self.tmp, "house.blend")
        with open(self.blend, "wb") as f:
            f.write(b"BLENDER-v5")
        self.blender = os.path.join(self.tmp, "blender.exe")
        with open(self.blender, "wb") as f:
            f.write(b"MZ")
        self.info = {"ok": True, "blend": self.blend, "scene": "SceneA",
                     "scenes": ["SceneA"], "engine": "CYCLES"}

    def tearDown(self):
        if self._old is None:
            os.environ.pop("BRC_APP_DIR", None)
        else:
            os.environ["BRC_APP_DIR"] = self._old
        shutil.rmtree(self.tmp, ignore_errors=True)

    def read(self, **kw):
        with mock.patch.object(insp.subprocess, "run",
                               return_value=FakeProc(self.info)) as run:
            out = insp.read_blend_info(self.blender, self.blend, **kw)
        return out, run.call_count


class TestCache(Base):
    def test_second_read_hits_cache(self):
        out1, calls1 = self.read(use_cache=True)
        self.assertEqual(calls1, 1)
        self.assertNotIn("from_cache", out1)

        out2, calls2 = self.read(use_cache=True)
        self.assertEqual(calls2, 0, "第二次不该再起 Blender")
        self.assertTrue(out2.get("from_cache"))
        self.assertEqual(out2["scene"], "SceneA")

    def test_without_cache_always_runs(self):
        self.read(use_cache=False)
        _, calls = self.read(use_cache=False)
        self.assertEqual(calls, 1)

    def test_force_read_updates_cache(self):
        """强制重读拿到的新结果要写进缓存，否则下次自动读又回到旧值。"""
        self.read(use_cache=True)
        self.info = {"ok": True, "blend": self.blend, "scene": "SceneB",
                     "scenes": ["SceneB"], "engine": "BLENDER_EEVEE"}
        out, calls = self.read(use_cache=False)
        self.assertEqual(calls, 1)
        self.assertEqual(out["scene"], "SceneB")
        out2, calls2 = self.read(use_cache=True)
        self.assertEqual(calls2, 0)
        self.assertEqual(out2["scene"], "SceneB")

    def test_mtime_change_invalidates(self):
        self.read(use_cache=True)
        st = os.stat(self.blend)
        os.utime(self.blend, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9))
        _, calls = self.read(use_cache=True)
        self.assertEqual(calls, 1, "文件改过就该重读")

    def test_size_change_invalidates(self):
        self.read(use_cache=True)
        st = os.stat(self.blend)
        with open(self.blend, "ab") as f:
            f.write(b"X")
        os.utime(self.blend, ns=(st.st_atime_ns, st.st_mtime_ns))  # 只改大小、时间戳复原
        _, calls = self.read(use_cache=True)
        self.assertEqual(calls, 1, "大小变了也算改过")

    def test_other_blender_invalidates(self):
        self.read(use_cache=True)
        other = os.path.join(self.tmp, "blender2.exe")
        with open(other, "wb") as f:
            f.write(b"MZ")
        with mock.patch.object(insp.subprocess, "run",
                               return_value=FakeProc(self.info)) as run:
            insp.read_blend_info(other, self.blend, use_cache=True)
        self.assertEqual(run.call_count, 1, "换了 blender 版本就该重读")

    def test_broken_cache_file_falls_back(self):
        self.read(use_cache=True)
        d = insp.cache_dir()
        for name in os.listdir(d):
            if name.endswith(".json"):
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write("{ 坏掉的 json")
        out, calls = self.read(use_cache=True)
        self.assertEqual(calls, 1, "缓存坏了必须回落去真读")
        self.assertTrue(out.get("ok"))

    def test_failed_read_does_not_cache(self):
        self.info = {"ok": False, "error": "读不动"}
        self.read(use_cache=True)
        d = insp.cache_dir()
        self.assertEqual([n for n in os.listdir(d) if n.endswith(".json")], [],
                         "失败结果不能进缓存，否则会一直返回失败")

    def test_no_app_dir_still_reads(self):
        """缓存目录不可用时，读取本身不受影响。"""
        os.environ["BRC_APP_DIR"] = os.path.join(self.tmp, "blocked")
        open(os.path.join(self.tmp, "blocked"), "w").close()   # 同名文件占位
        out, calls = self.read(use_cache=True)
        self.assertEqual(calls, 1)
        self.assertTrue(out.get("ok"))


if __name__ == "__main__":
    unittest.main()
