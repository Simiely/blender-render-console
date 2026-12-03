# -*- coding: utf-8 -*-
"""降噪数据流的端到端单测（不碰 tkinter、不启动 Blender）。

降噪横跨五处，任何一处漏了都会表现为"界面选了但没生效"或"存档重建后参数悄悄变了"：
    界面变量 → FormModel → JobConfig(存档) → driver 下发 → 读配置回填

这里把**四段的转换**都钉住，真机渲染由冒烟脚本覆盖。
"""

import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from brconsole.core import JobConfig                          # noqa: E402
from brconsole.guimodel import (KEEP, FormModel,  # noqa: E402
                                fields_from_detail)
from brconsole.inspect import summarize                        # noqa: E402


class TestFormToConfig(unittest.TestCase):
    def setUp(self):
        # to_config 会校验工程存在 —— 用真临时文件，别去 mock 业务校验
        self.tmp = tempfile.mkdtemp(prefix="brc-denoise-")
        self.blend = os.path.join(self.tmp, "a.blend")
        with open(self.blend, "wb") as f:
            f.write(b"BLENDER-v5")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _cfg(self, denoise, denoiser=KEEP):
        fm = FormModel(blend=self.blend,
                       segments=[{"start": "1", "end": "3", "step": "1"}],
                       output=os.path.join(self.tmp, "out", "f_####"),
                       denoise=denoise, denoiser=denoiser)
        cfg, errors, _warns = fm.to_config()
        self.assertEqual(errors, [])
        return cfg

    def test_keep_means_none(self):
        cfg = self._cfg(KEEP)
        self.assertIsNone(cfg.denoise)
        self.assertIsNone(cfg.denoiser)

    def test_on_is_true(self):
        self.assertIs(self._cfg("ON", "OPTIX").denoise, True)

    def test_off_is_false(self):
        self.assertIs(self._cfg("OFF").denoise, False)

    def test_off_drops_denoiser(self):
        """关闭降噪时不该留一个"选了 OptiX 但已关闭"的自相矛盾组合。"""
        self.assertIsNone(self._cfg("OFF", "OPTIX").denoiser)

    def test_denoiser_passed_through(self):
        self.assertEqual(self._cfg("ON", "OPENIMAGEDENOISE").denoiser,
                         "OPENIMAGEDENOISE")


class TestConfigRoundTrip(unittest.TestCase):
    def test_to_dict_from_dict_keeps_denoise(self):
        """存档重建必须保留降噪 —— 漏了就是"续跑时参数悄悄变了"。"""
        cfg = JobConfig("a.blend", [1, 2], "D:/out/f_####",
                        denoise=True, denoiser="OPTIX")
        back = JobConfig.from_dict(cfg.to_dict())
        self.assertIs(back.denoise, True)
        self.assertEqual(back.denoiser, "OPTIX")

    def test_old_archive_without_field(self):
        """老存档没有这两个键 → None（保持工程设置），不能报错。"""
        cfg = JobConfig.from_dict({"blend": "a.blend", "frames": [1],
                                   "output_template": "D:/o_####"})
        self.assertIsNone(cfg.denoise)
        self.assertIsNone(cfg.denoiser)


class TestFormFromConfig(unittest.TestCase):
    def test_true_maps_to_on(self):
        fm = FormModel.from_config({"blend": "a.blend", "frames": [1],
                                    "output_template": "D:/o_####",
                                    "denoise": True, "denoiser": "OPTIX"})
        self.assertEqual(fm.denoise, "ON")
        self.assertEqual(fm.denoiser, "OPTIX")

    def test_false_maps_to_off(self):
        fm = FormModel.from_config({"blend": "a.blend", "frames": [1],
                                    "output_template": "D:/o_####",
                                    "denoise": False})
        self.assertEqual(fm.denoise, "OFF")

    def test_none_maps_to_keep(self):
        fm = FormModel.from_config({"blend": "a.blend", "frames": [1],
                                    "output_template": "D:/o_####"})
        self.assertEqual(fm.denoise, KEEP)
        self.assertEqual(fm.denoiser, KEEP)


class TestFieldsFromDetail(unittest.TestCase):
    def test_cycles_denoise_read(self):
        out = fields_from_detail({"engine": "CYCLES", "use_denoising": True,
                                  "denoiser": "OPTIX"})
        self.assertEqual(out.get("denoise"), "ON")
        self.assertEqual(out.get("denoiser"), "OPTIX")

    def test_cycles_denoise_off(self):
        out = fields_from_detail({"engine": "CYCLES", "use_denoising": False})
        self.assertEqual(out.get("denoise"), "OFF")

    def test_eevee_has_no_denoise_keys(self):
        """EEVEE/Workbench 读不到降噪 → 不填，界面保持原值（不能显示成"关闭"）。"""
        out = fields_from_detail({"engine": "BLENDER_EEVEE", "samples": 64})
        self.assertNotIn("denoise", out)
        self.assertNotIn("denoiser", out)

    def test_unknown_denoiser_ignored(self):
        out = fields_from_detail({"engine": "CYCLES", "use_denoising": True,
                                  "denoiser": "SOMETHING_NEW"})
        self.assertEqual(out.get("denoise"), "ON")
        self.assertNotIn("denoiser", out)


class TestSummarize(unittest.TestCase):
    def _base(self, **kw):
        d = {"ok": True, "blend": "D:/a/s.blend", "scene": "S", "engine": "CYCLES",
             "resolution": [10, 10], "resolution_percentage": 100, "samples": 64,
             "frame_start": 1, "frame_end": 1, "frame_step": 1, "output_path": ""}
        d.update(kw)
        return d

    def test_mentions_on_with_denoiser(self):
        s = summarize(self._base(use_denoising=True, denoiser="OPTIX"))
        self.assertIn("降噪 开", s)
        self.assertIn("OPTIX", s)

    def test_mentions_off(self):
        self.assertIn("降噪 关", summarize(self._base(use_denoising=False)))

    def test_silent_when_unknown(self):
        """读不到降噪时一个字都不提 —— 不能出现"降噪 None"。"""
        s = summarize(self._base())
        self.assertNotIn("降噪", s)
        self.assertNotIn("None", s)


if __name__ == "__main__":
    unittest.main()
