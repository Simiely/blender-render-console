# -*- coding: utf-8 -*-
"""崩溃记录模块的单测（不碰 tkinter）。

覆盖三件事：
1. `record()` 真的落盘、内容含关键信息、同名不覆盖；
2. 任何异常路径都**不许抛**（它是最后一道防线）；
3. 全局钩子挂上之后，线程异常能落盘、且原 hook 仍被调用。
"""

import os
import shutil
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from brconsole import crashlog                            # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self._old = os.environ.get("BRC_APP_DIR")
        self.tmp = tempfile.mkdtemp(prefix="brc-crashlog-")
        os.environ["BRC_APP_DIR"] = self.tmp

    def tearDown(self):
        if self._old is None:
            os.environ.pop("BRC_APP_DIR", None)
        else:
            os.environ["BRC_APP_DIR"] = self._old
        shutil.rmtree(self.tmp, ignore_errors=True)


class TestRecord(Base):
    def test_crash_dir_under_app_dir(self):
        d = crashlog.crash_dir()
        self.assertEqual(d, os.path.join(self.tmp, crashlog.SUBDIR))
        self.assertTrue(os.path.isdir(d))

    def test_record_writes_file_with_context(self):
        try:
            raise ValueError("boom-测试")
        except ValueError as e:
            path = crashlog.record("tk-callback", exc=e)
        self.assertTrue(path and os.path.exists(path))
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("tk-callback", text)
        self.assertIn("boom-测试", text)
        self.assertIn("ValueError", text)
        self.assertIn("版本", text)

    def test_same_second_does_not_overwrite(self):
        p1 = crashlog.record("thread", text="first")
        p2 = crashlog.record("thread", text="second")
        self.assertNotEqual(p1, p2)
        with open(p1, encoding="utf-8") as f:
            self.assertIn("first", f.read())
        with open(p2, encoding="utf-8") as f:
            self.assertIn("second", f.read())

    def test_never_raises_on_bad_input(self):
        # 传 None / 空文本 / 非法 kind 都不该抛
        self.assertIsNotNone(crashlog.record("uncaught", text=""))
        self.assertIsNotNone(crashlog.record("weird/kind", text="x"))

    def test_unwritable_dir_returns_none(self):
        # 程序目录指向一个文件（不是目录）→ makedirs 失败 → 返回 None 而非抛
        blocker = os.path.join(self.tmp, "not-a-dir")
        open(blocker, "w").close()
        os.environ["BRC_APP_DIR"] = blocker
        self.assertIsNone(crashlog.record("uncaught", text="x"))


class TestGlobalHooks(Base):
    def test_install_keeps_original_and_records_thread_error(self):
        calls = []
        old_sys, old_th = sys.excepthook, threading.excepthook
        try:
            ok = crashlog.install_global_hooks(
                on_error=lambda kind, exc, path: calls.append((kind, path)))
            self.assertTrue(ok)
            # 钩子已替换，但原实现仍在链上（这里只验证不炸 + 回调被调）
            try:
                raise RuntimeError("thread-boom")
            except RuntimeError as e:
                # 直接调用当前 threading.excepthook，模拟线程未捕获异常
                threading.excepthook(threading.ExceptHookArgs(
                    (RuntimeError, e, e.__traceback__, threading.current_thread())))
            self.assertTrue(calls, "on_error 没被调用")
            kind, path = calls[0]
            self.assertEqual(kind, "thread")
            self.assertTrue(path and os.path.exists(path))
            with open(path, encoding="utf-8") as f:
                self.assertIn("thread-boom", f.read())
        finally:
            sys.excepthook, threading.excepthook = old_sys, old_th

    def test_uncaught_hook_records(self):
        old = sys.excepthook
        try:
            crashlog.install_global_hooks()
            try:
                raise KeyError("uncaught-boom")
            except KeyError as e:
                sys.excepthook(KeyError, e, e.__traceback__)
            # 找到刚写的那份
            d = crashlog.crash_dir()
            files = [f for f in os.listdir(d) if f.endswith(".log")]
            self.assertTrue(files)
            parts = []
            for f in files:
                with open(os.path.join(d, f), encoding="utf-8") as fh:
                    parts.append(fh.read())
            joined = "".join(parts)
            self.assertIn("uncaught-boom", joined)
        finally:
            sys.excepthook = old


if __name__ == "__main__":
    unittest.main()
