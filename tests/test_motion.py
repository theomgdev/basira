import unittest
from unittest.mock import Mock

import numpy as np
from basira import (
    Detection,
    Frame,
    MotionMap,
    OCR,
    Point,
    Region,
    TextHit,
    TextSet,
    Vision,
)


def frame(img, x=-8):
    return Frame(img.copy(), Point(x, 10), 0, 1, "replay")


class MotionTests(unittest.TestCase):
    def setUp(self):
        self.a = np.zeros((9, 13, 4), np.uint8)
        self.b = self.a.copy()
        self.b[:8, 4:8, 1] = 255
        self.b[8, 12, 2] = 255
        self.m = MotionMap(tile=4).update(frame(self.a))

    def test_baseline_reset_move(self):
        self.assertFalse(self.m.ready)
        self.assertEqual(self.m.regions("static"), [])
        self.m.update(frame(self.b)).update(frame(self.b, x=1))
        self.assertEqual(self.m.samples, 1)
        self.assertIsNone(self.m.focus())
        self.m.reset()
        self.assertIsNone(self.m.frame)
        self.assertEqual(self.m.score((1, 10)), 0)

    def test_relative_mask_tracks_resize_and_translation(self):
        m = MotionMap(tile=10, exclude_relative=[(0.1, 0, 0.2, 1)])
        for width, x in [(100, -80), (200, 40)]:
            a = np.zeros((20, width, 4), np.uint8)
            m.update(frame(a, x))
            self.assertFalse(m.ready)
            m.update(frame(a + 255, x))
            self.assertFalse(m.allows((x + width // 5, 12)))
            self.assertTrue(m.allows((x + width * 3 // 10, 12)))
            self.assertTrue(m.allows((x, 12)))
        with self.assertRaises(ValueError):
            MotionMap(exclude_relative=[(0.8, 0, 0.4, 1)])

    def test_edge_and_merge(self):
        self.m.update(frame(self.b))
        self.assertEqual(
            self.m.regions("low"), [Region(-4, 10, 4, 8), Region(4, 18, 1, 1)]
        )
        self.assertEqual(self.m.focus(padding=99), self.m.bounds)
        self.assertEqual(self.m.focus(), Region(-4, 10, 9, 9))
        self.assertFalse(self.m.allows((5, 18), "static"))
        self.assertFalse(self.m.allows((-9, 10), "static"))

    def test_static_low_hot_and_decay(self):
        self.m.update(frame(self.b)).update(frame(self.a))
        self.assertTrue(self.m.allows((-4, 10), "hot"))
        self.assertTrue(self.m.allows((-8, 10), "static"))
        for _ in range(16):
            self.m.update(frame(self.a))
        self.assertIsNone(self.m.focus())
        self.assertEqual(self.m.regions("static"), [self.m.bounds])

    def test_alpha_noise_and_signed_deltas(self):
        self.b[..., 3] = 255
        self.b[:4, :4, 0] = 12
        self.m.update(frame(self.b)).update(frame(self.a))
        self.assertEqual(self.m.score((-8, 10)), 0)
        self.assertAlmostEqual(self.m.score((-4, 10)), 0.36)
        self.m.heat[:] = 0
        self.assertTrue(self.m.mask().any())

    def test_exclusion_never_static_or_hot(self):
        m = MotionMap(tile=4, exclude=[(-3, 10, 1, 9), (5, 18, 2, 1)])
        m.update(frame(self.a)).update(frame(self.b))
        self.assertEqual(m.regions(), [Region(4, 18, 1, 1)])
        self.assertFalse(m.allows((-4, 10), "static"))
        self.assertEqual(m.score((-4, 10)), 0)

    def test_crop_stride_one(self):
        m = MotionMap((-6, 10, 6, 5), tile=3, stride=1)
        self.a[1, 3, 0] = 255
        m.update(frame(self.a)).update(frame(self.b))
        self.assertEqual(m.frame.origin, (-6, 10))
        self.assertTrue(m.allows((-5, 11)))
        with self.assertRaises(ValueError):
            m.update(frame(self.a, 0))

    def test_soft_and_hard(self):
        m = self.m.update(frame(self.b)).update(frame(self.a))
        still = Detection("a", 0.95, Region(-8, 10, 2, 2))
        moving = Detection("b", 0.6, Region(-4, 10, 2, 2))
        hits = [still, moving]
        self.assertEqual(m.rank(hits, bias=0), hits)
        self.assertEqual(m.rank(hits), hits[::-1])
        self.assertEqual(m.rank(hits, kind="hot"), [moving])

    def test_idle_skips_models_and_active_reuses_frame(self):
        source = Mock()
        m = MotionMap(tile=4, source=source).update(frame(self.a)).update(frame(self.a))
        self.assertEqual(m.look(), [])
        self.assertEqual(m.read(), [])
        self.assertFalse(source.mock_calls)
        m.update(frame(self.b))
        source.vision.detect.return_value = []
        m.look("bus", padding=0)
        source.vision.detect.assert_called_once_with(
            m.frame, ["bus"], region=m.focus(), confidence=None
        )
        source.ocr.read.return_value = TextSet(
            [TextHit("AB", 0.8, Region(-8, 10, 8, 4))], 1, "en", 0
        )
        self.assertFalse(m.read("A"))
        self.assertTrue(m.read("B"))
        source.grab.assert_not_called()

    def test_replay_cache_identity_and_threshold(self):
        f = frame(self.a)
        ocr = OCR()
        engine = Mock(return_value=None)
        ocr._get_engine = Mock(return_value=engine)
        ocr.read(f)
        ocr.read(f)
        ocr.read(f, confidence=0.99)
        ocr.read(frame(self.b))
        self.assertEqual(engine.call_count, 3)
        vision = Vision()
        model = Mock()
        model.predict.return_value = []
        vision._ensure_model = Mock(return_value=model)
        for sample in (f, f, frame(self.b)):
            vision.detect(sample)
        self.assertEqual(model.predict.call_count, 2)

    def test_validation(self):
        for opts in (
            dict(stride=0),
            dict(alpha=0),
            dict(coverage=2),
            dict(quiet=0.9),
            dict(tile=3),
            dict(tolerance=-2),
            dict(within=(1, 2, 0, 5)),
        ):
            with self.assertRaises(ValueError):
                MotionMap(**opts)
        with self.assertRaises(ValueError):
            self.m.mask("typo")
        with self.assertRaises(RuntimeError):
            self.m.update()

    def test_random_grid_matches_reference(self):
        rng = np.random.default_rng(19)
        for h, w in [(1, 1), (9, 12), (23, 53), (120, 93)]:
            m = MotionMap(tile=6, stride=2, coverage=1, alpha=1)
            a = rng.integers(0, 30, (h, w, 4), dtype=np.uint8)
            b = rng.integers(0, 30, (h, w, 4), dtype=np.uint8)
            m.update(frame(a)).update(frame(b))
            changed = (np.abs(a[..., :3].astype(int) - b[..., :3]) > 12).any(axis=2)
            expected = [
                [changed[y : y + 6 : 2, x : x + 6 : 2].mean() for x in range(0, w, 6)]
                for y in range(0, h, 6)
            ]
            np.testing.assert_allclose(m.heat, expected)
            seen = np.zeros((h, w), int)
            for kind in ("static", "low", "hot"):
                for x, y, rw, rh in m.regions(kind):
                    seen[y - 10 : y - 10 + rh, x + 8 : x + 8 + rw] += 1
            np.testing.assert_array_equal(seen, 1)
